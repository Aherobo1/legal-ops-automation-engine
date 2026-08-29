import os
import traceback
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from werkzeug.utils import secure_filename
from flasgger import Swagger

from services.ai_extractor import extract_text_from_file, analyze_document_with_gemini, analyze_matter_data, classify_legal_event_with_gemini
from services.wisetime import create_wisetime_tags, validate_tag
from services.time_engine import calculate_deadlines

load_dotenv()

app = Flask(__name__)
CORS(app)

# ---- Swagger / OpenAPI configuration ----
swagger_config = {
    "headers": [],
    "specs": [
        {
            "endpoint": "apispec",
            "route": "/apispec.json",
            "rule_filter": lambda rule: True,
            "model_filter": lambda tag: True,
        }
    ],
    "static_url_path": "/flasgger_static",
    "swagger_ui": True,
    "specs_route": "/apidocs/"
}

swagger_template = {
    "info": {
        "title": "Legal Ops Automation Engine — Legal Tag Intelligence API",
        "description": (
            "Extracts tags from Clio matter data and PDF documents, "
            "then syncs them to WiseTime as individual tags.\n\n"
            "**Two main endpoints:**\n"
            "- `POST /process-matter` — structured JSON from Clio\n"
            "- `POST /process-document` — PDF, DOCX, JPG, PNG upload via multipart form-data\n\n"
            "Both endpoints check WiseTime for existing tags before creating new ones "
            "(no duplicates)."
        ),
        "version": "1.0.0",
        "contact": {
            "name": "MKD Projects"
        }
   },
    "basePath": "/",
    "schemes": ["http", "https"]
}

swagger = Swagger(app, config=swagger_config, template=swagger_template)

# Configure Uploads
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 20 * 1024 * 1024  # 20 MB limit


@app.route('/', methods=['GET'])
def health_check():
    """
    Health Check
    ---
    tags:
      - Status
    summary: Check if the API is running
    responses:
      200:
        description: API is running
        schema:
          type: object
          properties:
            status:
              type: string
              example: running
            service:
              type: string
              example: "Legal Ops Automation Engine — Legal Tag Intelligence API"
            endpoints:
              type: object
    """
    return jsonify({
        "status": "running",
        "service": "Legal Ops Automation Engine — Legal Tag Intelligence API",
        "endpoints": {
            "POST /process-matter": "Extract tags from Clio matter data (JSON body)",
            "POST /process-document": "Extract tags from uploaded document — PDF, DOCX, JPG, PNG (multipart form-data)",
            "POST /calculate-deadlines": "Calculate Strategic Docket Phase 2 legal deadlines",
            "POST /classify-event": "Classify raw legal text into a structured Time Engine event"
        }
    }), 200


# ================================================================
# API 1: PROCESS MATTER  (Clio dashboard structured data)
# ================================================================
@app.route('/process-matter', methods=['POST'])
def process_matter():
    """
    Process Clio Matter Data
    ---
    tags:
      - Tag Extraction
    summary: Extract tags from structured Clio matter JSON and sync to WiseTime
    description: |
      Accepts JSON with matter + relationships from the Clio dashboard.
      Extracts guaranteed tags (client, plaintiffs, defendants, counsel,
      court number, matter type) and optional AI-enhanced tags.
      Creates each one as an individual WiseTime tag.

      **Duplicate handling:** Each tag is checked against WiseTime before creation.
      If a tag with the same `externalId` already exists, it is skipped.
    consumes:
      - application/json
    produces:
      - application/json
    parameters:
      - in: body
        name: body
        required: true
        description: Matter data and relationships from Clio
        schema:
          type: object
          required:
            - matter
          properties:
            matter:
              type: object
              required:
                - id
              properties:
                id:
                  type: integer
                  example: 12345
                  description: "**Required.** The Clio matter ID."
                display_number:
                  type: string
                  example: "00001"
                description:
                  type: string
                  example: "Cowart v. ILA"
                client:
                  type: object
                  properties:
                    name:
                      type: string
                      example: "Stephan Cowart"
                    primary_email_address:
                      type: string
                      example: "scowart@email.com"
                matter_number:
                  type: string
                  example: "23-CV-18492"
                  description: "Court / case / docket number"
                practice_area:
                  type: string
                  example: "Litigation"
                custom_field_values:
                  type: array
                  items:
                    type: object
                    properties:
                      field_name:
                        type: string
                      value:
                        type: string
            relationships:
              type: array
              description: "List of related parties (plaintiffs, defendants, counsel, etc.)"
              items:
                type: object
                properties:
                  role:
                    type: string
                    example: "Plaintiff"
                  name:
                    type: string
                    example: "Stephan Cowart"
                  email:
                    type: string
                    example: "courtney@lawfirm.com"
    responses:
      200:
        description: Tags extracted and synced successfully
        schema:
          type: object
          properties:
            success:
              type: boolean
              example: true
            source:
              type: string
              example: "Clio Dashboard"
            matter_id:
              type: integer
              example: 12345
            matter_description:
              type: string
              example: "Cowart v. ILA"
            tags_generated:
              type: integer
              example: 7
            tags:
              type: array
              items:
                type: object
                properties:
                  type:
                    type: string
                    example: "Client"
                  value:
                    type: string
                    example: "Stephan Cowart"
            wisetime:
              type: object
              properties:
                created:
                  type: integer
                already_existed:
                  type: integer
                skipped_invalid:
                  type: integer
                details:
                  type: array
                  items:
                    type: object
      400:
        description: Missing or invalid request body
        schema:
          type: object
          properties:
            error:
              type: string
              example: "matter.id is required"
      500:
        description: Server error
        schema:
          type: object
          properties:
            error:
              type: string
    """
    data = request.json
    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400

    matter = data.get('matter', {})
    relationships = data.get('relationships', [])
    matter_id = matter.get('id')
    matter_desc = matter.get('description', '')

    if not matter_id:
        return jsonify({"error": "matter.id is required"}), 400

    print(f"\n{'='*60}")
    print(f"📋 PROCESS MATTER: {matter.get('display_number')} — {matter_desc}")
    print(f"{'='*60}")

    try:
        # ----------------------------------------------------------
        # STEP 1: Build GUARANTEED tags from structured Clio data
        # ----------------------------------------------------------
        tags = []

        # 1️⃣ Client Name (with contact info in keywords)
        client_data = matter.get('client') or {}
        client_name = client_data.get('name', '').strip()
        client_email = client_data.get('primary_email_address', '').strip()
        client_phone = client_data.get('primary_phone_number', '').strip()
        client_address = client_data.get('primary_address', '').strip()

        if client_name and validate_tag(client_name):
            client_tag = {
                'type': 'Client',
                'value': client_name,
                'description': f'Client Name',
                'externalId': f'clio-client-{matter_id}'
            }
            # Add contact info to be included in keywords
            if client_email:
                client_tag['email'] = client_email
            if client_phone:
                client_tag['phone'] = client_phone
            if client_address:
                client_tag['address'] = client_address
            tags.append(client_tag)

        # 3️⃣ Court / Case Number
        court_number = matter.get('matter_number', '').strip()
        if not court_number:
            # Try custom fields
            for cf in matter.get('custom_field_values', []):
                fn = (cf.get('field_name') or '').lower()
                if any(kw in fn for kw in ['court', 'case', 'docket', 'file number']):
                    court_number = str(cf.get('value', '')).strip()
                    break
        if court_number and validate_tag(court_number):
            tags.append({
                'type': 'Court Number',
                'value': court_number,
                'description': f'Court Case Number | {matter_desc}',
                'externalId': f'clio-court-{matter_id}'
            })

        # 4️⃣ 5️⃣ 6️⃣ 7️⃣ Relationships — plaintiffs, defendants, counsel
        for rel in relationships:
            role = rel.get('role', '').strip()
            name = rel.get('name', '').strip()
            email = rel.get('email', '').strip()
            phone = rel.get('phone', '').strip()
            address = rel.get('address', '').strip()
            role_lower = role.lower()

            if 'plaintiff' in role_lower:
                label = 'Plaintiff'
            elif 'defendant' in role_lower:
                label = 'Defendant'
            elif 'counsel' in role_lower or 'opposing' in role_lower:
                label = 'Opposing Counsel'
            elif 'witness' in role_lower:
                label = 'Witness'
            elif 'judge' in role_lower:
                label = 'Judge'
            else:
                # Skip non-legal roles (don't create "Related Party" tags)
                continue

            # Tag for the name (with phone/email/address in keywords)
            if name and validate_tag(name):
                tag_data = {
                    'type': label,
                    'value': name,
                    'description': f'{label}',
                    'externalId': f'clio-party-{name.lower().replace(" ", "-")}-{matter_id}'
                }
                # Add contact info to be included in keywords
                if phone:
                    tag_data['phone'] = phone
                if email:
                    tag_data['email'] = email
                if address:
                    tag_data['address'] = address
                tags.append(tag_data)

            # Tag for opposing counsel email (VERY IMPORTANT)
            if label == 'Opposing Counsel' and email and '@' in email:
                tags.append({
                    'type': 'Opposing Counsel Email',
                    'value': email,
                    'description': f'Opposing Counsel Email | {name}',
                    'externalId': f'clio-email-opp-{name.lower().replace(" ", "-")}-{matter_id}'
                })

        # 8️⃣ Client Email (separate tag for email searchability)
        if client_email and '@' in client_email:
            tags.append({
                'type': 'Client Email',
                'value': client_email,
                'description': f'Client Email | {client_name}',
                'externalId': f'clio-email-client-{matter_id}'
            })

        # NOTE: Matter Type / Practice Area tags removed per client feedback
        # (not useful for time tracking filtering)

        # ----------------------------------------------------------
        # STEP 2: Deduplicate
        # ----------------------------------------------------------
        seen = set()
        deduped = []
        for t in tags:
            key = t['value'].lower().strip()
            if key not in seen:
                seen.add(key)
                deduped.append(t)

        print(f"  📌 Total unique tags: {len(deduped)}")
        for t in deduped:
            print(f"     • [{t['type']}] {t['value']}")

        # ----------------------------------------------------------
        # STEP 3: Create tags in WiseTime (one per entity)
        # ----------------------------------------------------------
        results = create_wisetime_tags(matter_id, matter_desc, deduped, document_id=None, filename=None)

        created_count = sum(1 for r in results if r.get('action') == 'created')
        existed_count = sum(1 for r in results if r.get('exists'))
        skipped_count = sum(1 for r in results if r.get('skipped'))

        return jsonify({
            "success": True,
            "source": "Clio Dashboard",
            "matter_id": matter_id,
            "matter_description": matter_desc,
            "tags_generated": len(deduped),
            "tags": [{"type": t["type"], "value": t["value"]} for t in deduped],
            "wisetime": {
                "created": created_count,
                "already_existed": existed_count,
                "skipped_invalid": skipped_count,
                "details": results
            }
        })

    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


# ================================================================
# API 2: PROCESS DOCUMENT  (PDF file upload via form-data)
# ================================================================
@app.route('/process-document', methods=['POST'])
def process_document():
    """
    Process Document (PDF, DOCX, JPG, PNG)
    ---
    tags:
      - Tag Extraction
    summary: Extract tags from an uploaded document and sync to WiseTime
    description: |
      Accepts a file (PDF, DOCX, JPG, PNG) via multipart/form-data.

      **Flow:**
      1. Save the uploaded file temporarily to the server
      2. Extract text (pdfplumber for PDF, python-docx for DOCX, pytesseract OCR for images)
      3. Use AI to find tags (plaintiffs, defendants,
         court references, counsel, etc.)
      4. For each tag → CHECK if it already exists in WiseTime
         → if it exists  → skip (no duplicates)
         → if it doesn't → create it
      5. Delete the temp file from the server immediately

      **Supported file types:** PDF, DOCX, JPG, JPEG, PNG, TIFF, BMP

      **Important:** `matter_id` is **required** in form-data so that tags
      are scoped to the correct Clio matter in WiseTime.
    consumes:
      - multipart/form-data
    produces:
      - application/json
    parameters:
      - in: formData
        name: file
        type: file
        required: true
        description: "**Required.** The file to analyze (PDF, DOCX, JPG, PNG)."
      - in: formData
        name: matter_id
        type: string
        required: true
        description: "**Required.** The Clio matter ID (used as WiseTime externalId scope)."
        example: "12345"
      - in: formData
        name: matter_name
        type: string
        required: false
        description: "Optional human-readable matter name (used in tag descriptions)."
        example: "Cowart v. ILA"
      - in: formData
        name: document_id
        type: string
        required: false
        description: "Optional document ID to include in WiseTime tag keywords."
        example: "doc_12345"
    responses:
      200:
        description: Tags extracted and synced successfully (or no text found)
        schema:
          type: object
          properties:
            success:
              type: boolean
              example: true
            source:
              type: string
              example: "AI Document Analysis"
            filename:
              type: string
              example: "complaint.pdf"
            text_length:
              type: integer
              example: 14520
            tags_extracted:
              type: integer
              example: 5
            tags:
              type: array
              items:
                type: object
                properties:
                  type:
                    type: string
                    example: "Defendant"
                  value:
                    type: string
                    example: "International Longshoremen's Association"
            wisetime:
              type: object
              properties:
                created:
                  type: integer
                already_existed:
                  type: integer
                skipped_invalid:
                  type: integer
                details:
                  type: array
                  items:
                    type: object
      400:
        description: Missing file or matter_id
        schema:
          type: object
          properties:
            error:
              type: string
              example: "matter_id is required in form-data"
      500:
        description: Server error
        schema:
          type: object
          properties:
            error:
              type: string
    """
    # ---- Validate request ----
    if 'file' not in request.files:
        return jsonify({"error": "No 'file' field in form-data. Upload a PDF, DOCX, JPG, or PNG."}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "Empty filename"}), 400

    # Validate file type
    allowed_extensions = {'.pdf', '.docx', '.jpg', '.jpeg', '.png', '.tiff', '.bmp'}
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in allowed_extensions:
        return jsonify({
            "error": f"Unsupported file type: {ext}. Supported: PDF, DOCX, JPG, PNG, TIFF, BMP"
        }), 400

    matter_id = request.form.get('matter_id', '').strip()
    matter_name = request.form.get('matter_name', '').strip()
    document_id = request.form.get('document_id', '').strip() or None

    if not matter_id:
        return jsonify({"error": "matter_id is required in form-data"}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)

    print(f"\n{'='*60}")
    print(f"📄 PROCESS DOCUMENT: {filename}")
    print(f"   Matter ID:   {matter_id}")
    print(f"   Matter Name: {matter_name or '(not provided)'}")
    print(f"{'='*60}")

    try:
        # ---- STEP 1: Save file temporarily ----
        file.save(filepath)
        print(f"  💾 Saved temp file: {filepath}")

        # ---- STEP 2: Use Gemini to analyze the document directly ----
        # Gemini handles OCR + text extraction + AI analysis in one call
        extracted_tags = analyze_document_with_gemini(filepath)

        # Validate & deduplicate locally
        seen = set()
        valid_tags = []
        for t in extracted_tags:
            val = t.get('value', '').strip()
            if val and len(val) >= 2:  # Allow short values like case numbers
                key = val.lower()
                if key not in seen:
                    seen.add(key)
                    valid_tags.append(t)

        print(f"  📌 Extracted {len(valid_tags)} unique tags from document")
        for t in valid_tags:
            print(f"     • [{t['type']}] {t['value']}")

        # ---- STEP 4: Sync to WiseTime (check-then-create) ----
        # create_wisetime_tags checks each tag against WiseTime:
        #   → exists?  skip
        #   → new?     create
        wisetime_results = create_wisetime_tags(
            matter_id,
            matter_name,
            valid_tags,
            document_id,
            filename
        )

        # ---- STEP 5: Delete the temp file immediately ----
        os.remove(filepath)
        print(f"  🗑️  Deleted temp file: {filename}")

        # ---- Build response ----
        created_count = sum(1 for r in wisetime_results if r.get('action') == 'created')
        existed_count = sum(1 for r in wisetime_results if r.get('exists'))
        skipped_count = sum(1 for r in wisetime_results if r.get('skipped'))

        return jsonify({
            "success": True,
            "source": "Gemini AI Document Analysis",
            "filename": filename,
            "tags_extracted": len(valid_tags),
            "tags": [{"type": t["type"], "value": t["value"]} for t in valid_tags],
            "wisetime": {
                "created": created_count,
                "already_existed": existed_count,
                "skipped_invalid": skipped_count,
                "details": wisetime_results
            }
        })

    except Exception as e:
        # Always clean up the file no matter what
        if os.path.exists(filepath):
            os.remove(filepath)
            print(f"  🗑️  Deleted temp file (error cleanup): {filename}")
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


# ================================================================
# API 3: TIME ENGINE (Calculate Legal Deadlines)
# ================================================================
@app.route('/calculate-deadlines', methods=['POST'])
def calculate_deadlines_endpoint():
    """
    Calculate Legal Deadlines (Phase 2 Time Engine)
    ---
    tags:
      - Deadlines
    summary: Calculate procedural deadlines from a triggering event based on GA Civil Practice Rules
    description: |
      Calculates cascading calendar events based on Georgia Civil Practice Act rules.
      Supports multiple chains: COMPLAINT, MOTIONS, SUMMARY_JUDGEMENT, POST_JUDGEMENT, DISCOVERY.
    consumes:
      - application/json
    produces:
      - application/json
    parameters:
      - in: body
        name: body
        required: true
        description: JSON containing chain_type and required specific fields
        schema:
          type: object
          properties:
            chain_type:
              type: string
              example: "COMPLAINT"
    responses:
      200:
        description: List of generated calendar events
      400:
        description: Invalid request data
      500:
        description: Server error
    """
    data = request.json
    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400

    print(f"\n{'='*60}")
    print(f"🕒 CALCULATE DEADLINES: {data.get('chain_type')} Data: {data}")
    print(f"{'='*60}")

    try:
        result = calculate_deadlines(data)
        return jsonify({"success": True, **result}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


# ================================================================
# API 4: CLASSIFY LEGAL EVENT (Gemini NLP -> Time Engine JSON)
# ================================================================
@app.route('/classify-event', methods=['POST'])
def classify_event_endpoint():
    """
    Classify Legal Event for Time Engine
    ---
    tags:
      - Deadlines
    summary: Converts raw legal text (email + attachments) into the JSON format required by /calculate-deadlines
    consumes:
      - application/json
    produces:
      - application/json
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - text
          properties:
            text:
              type: string
              description: The raw text of the email and/or attachments
    """
    data = request.json
    if not data or 'text' not in data:
        return jsonify({"error": "Request body must contain 'text'"}), 400

    print(f"\n{'='*60}")
    print(f"🤖 CLASSIFY LEGAL EVENT")
    print(f"{'='*60}")

    try:
        classification = classify_legal_event_with_gemini(data['text'])
        print(f"  ✅ Result: {classification}")
        return jsonify({"success": True, "classification": classification}), 200
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


# ================================================================
if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    print(f"\n🚀 Legal Tag Intelligence API starting on port {port}")
    print(f"   POST /process-matter   — extract tags from Clio matter JSON")
    print(f"   POST /process-document — extract tags from uploaded document (PDF/DOCX/JPG/PNG)")
    print(f"   POST /calculate-deadlines — calculate legal calendar deadlines")
    print(f"   POST /classify-event — classify unstructured text for the Time Engine\n")
    app.run(host='0.0.0.0', port=port)