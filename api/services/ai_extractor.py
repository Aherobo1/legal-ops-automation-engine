import os
import json
import base64
import mimetypes
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ================================================================
# GEMINI API — handles OCR + AI analysis in one call
# ================================================================

def _get_gemini_key():
    """Get Gemini API key from environment."""
    return os.getenv("GEMINI_API_KEY")


def _file_to_base64(file_path: str) -> tuple:
    """Read file and return (base64_data, mime_type)."""
    mime_type, _ = mimetypes.guess_type(file_path)
    if mime_type is None:
        ext = os.path.splitext(file_path)[1].lower()
        mime_map = {
            '.pdf': 'application/pdf',
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.png': 'image/png',
            '.tiff': 'image/tiff',
            '.bmp': 'image/bmp',
        }
        mime_type = mime_map.get(ext, 'application/octet-stream')

    with open(file_path, 'rb') as f:
        data = base64.standard_b64encode(f.read()).decode('utf-8')
    return data, mime_type


def _extract_text_from_docx(file_path: str) -> str:
    """Extract text from a DOCX file using python-docx."""
    try:
        import docx
        doc = docx.Document(file_path)
        text = "\n".join([para.text for para in doc.paragraphs if para.text.strip()])
        return text
    except Exception as e:
        print(f"  ❌ DOCX read error: {e}")
        return ""


# ================================================================
# DOCUMENT ANALYSIS PROMPT
# ================================================================

DOCUMENT_ANALYSIS_PROMPT = """You are a legal document analyzer for a law firm's time-tracking system.

Analyze this document and extract ALL of the following information if present:

1. **plaintiff_names** — full names of every plaintiff in the case
2. **defendant_names** — full names of every defendant in the case  
3. **court_case_numbers** — court/case/docket/civil action file numbers.
   Look for: "Civil Action File No", "Case No", "Docket No", "File No".
   Examples: "25CV005306", "23-CV-18492", "2024-CP-123456"
4. **court_dates** — ONLY dates when someone must APPEAR IN COURT or ATTEND A HEARING.
   INCLUDE ONLY: hearing dates, trial dates, court appearance dates, motion hearing dates, deposition dates.
   MUST contain phrases like: "hearing on", "appear on", "trial date", "scheduled for", "set for hearing",
   "return date", "court date", "appearance required", "deposition on", "motion hearing".

   DO NOT INCLUDE (these are NOT court dates):
   - Filing dates (e.g., "Filed: January 15, 2025")
   - E-filing dates or timestamps
   - Document creation/submission dates
   - "Date:" stamps at top of documents
   - Signature dates
   - Service dates (e.g., "served on")
   - Deadline dates for filing documents (unless it's a court appearance)

   If unsure whether a date is a court appearance, DO NOT include it.
   Format: "YYYY-MM-DD HH:MM" or "YYYY-MM-DD"
5. **judge_names** — names of presiding judges
6. **opposing_counsel_names** — names of opposing attorneys
7. **court_names** — name of the court (e.g. "Superior Court of Fulton County")

RULES:
- Extract ALL names and case numbers you find
- For court_dates, ONLY extract actual court appearance/hearing dates (be very selective)
- Convert dates to ISO format (YYYY-MM-DD or YYYY-MM-DD HH:MM)
- If a field is not found in the document, return an empty array for that field
- Return ONLY valid JSON, no markdown, no explanation
- If this is not a legal document, return all empty arrays

Output format (JSON only):
{
  "plaintiff_names": ["..."],
  "defendant_names": ["..."],
  "court_case_numbers": ["..."],
  "court_dates": ["..."],
  "judge_names": ["..."],
  "opposing_counsel_names": ["..."],
  "court_names": ["..."]
}"""


def analyze_document_with_gemini(file_path: str) -> list:
    """
    Use Gemini to read the document (PDF, DOCX, image) and extract legal tags.
    Gemini handles OCR natively for images and scanned PDFs.
    For DOCX files, we extract text first and send as text.
    """
    api_key = _get_gemini_key()
    if not api_key:
        error_msg = "GEMINI_API_KEY not set in environment"
        print(f"  ❌ {error_msg}")
        raise ValueError(error_msg)

    try:
        ext = os.path.splitext(file_path)[1].lower()
        
        # Gemini API endpoint
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"

        # For DOCX files, extract text and send as text (Gemini doesn't support DOCX directly)
        if ext == '.docx':
            text = _extract_text_from_docx(file_path)
            if not text or len(text.strip()) < 20:
                print("  ⚠️ Could not extract text from DOCX")
                return []
            
            print(f"  📄 Sending DOCX text ({len(text)} chars) to Gemini for analysis...")
            
            payload = {
                "contents": [
                    {
                        "parts": [
                            {
                                "text": f"{DOCUMENT_ANALYSIS_PROMPT}\n\n---\nDOCUMENT TEXT:\n{text[:30000]}"
                            }
                        ]
                    }
                ],
                "generationConfig": {
                    "temperature": 0.1,
                    "topP": 0.95,
                    "topK": 40,
                    "maxOutputTokens": 8192,
                    "responseMimeType": "application/json"
                }
            }
        else:
            # For PDF and images, send as binary
            file_data, mime_type = _file_to_base64(file_path)
            print(f"  📄 Sending {mime_type} to Gemini for analysis...")

            payload = {
                "contents": [
                    {
                        "parts": [
                            {
                                "inline_data": {
                                    "mime_type": mime_type,
                                    "data": file_data
                                }
                            },
                            {
                                "text": DOCUMENT_ANALYSIS_PROMPT
                            }
                        ]
                    }
                ],
                "generationConfig": {
                    "temperature": 0.1,
                    "topP": 0.95,
                    "topK": 40,
                    "maxOutputTokens": 8192,
                    "responseMimeType": "application/json"
                }
            }

        response = requests.post(url, json=payload, timeout=120)
        
        # Check for HTTP errors and show the actual error message
        if response.status_code != 200:
            error_detail = response.text
            print(f"  ❌ Gemini API returned {response.status_code}: {error_detail}")
            raise Exception(f"Gemini API error ({response.status_code}): {error_detail}")

        result = response.json()

        # Check for API-level errors in the response
        if 'error' in result:
            error_msg = result['error'].get('message', str(result['error']))
            print(f"  ❌ Gemini API error: {error_msg}")
            raise Exception(f"Gemini API error: {error_msg}")

        # Extract the text response
        try:
            text_response = result['candidates'][0]['content']['parts'][0]['text']
            print(f"  📝 Gemini raw response: {text_response[:500]}...")
            data = json.loads(text_response)
        except (KeyError, IndexError) as e:
            print(f"  ❌ Could not parse Gemini response structure: {e}")
            print(f"  📋 Full response: {json.dumps(result, indent=2)}")
            raise Exception(f"Invalid Gemini response structure: {e}")
        except json.JSONDecodeError as e:
            print(f"  ❌ Could not parse Gemini JSON: {e}")
            print(f"  📋 Raw text: {text_response}")
            raise Exception(f"Invalid JSON from Gemini: {e}")

        # Convert to tag list
        tags = []
        _add_tags(tags, data.get('plaintiff_names', []), 'Plaintiff')
        _add_tags(tags, data.get('defendant_names', []), 'Defendant')
        _add_tags(tags, data.get('court_case_numbers', []), 'Court Reference')
        _add_tags(tags, data.get('court_dates', []), 'Court Date')
        _add_tags(tags, data.get('judge_names', []), 'Judge')
        _add_tags(tags, data.get('opposing_counsel_names', []), 'Opposing Counsel')
        # NOTE: Court Name tags removed per client feedback - not useful for filtering

        print(f"  ✅ Gemini extracted {len(tags)} tags")
        return tags

    except requests.exceptions.RequestException as e:
        error_msg = f"Gemini API connection error: {e}"
        print(f"  ❌ {error_msg}")
        raise Exception(error_msg)


# ================================================================
# GEMINI LEGAL EVENT CLASSIFICATION
# ================================================================

LEGAL_CLASSIFICATION_PROMPT = """You are an expert Georgia litigation paralegal.
Your job is to read an inbound court email and its attached documents, and figure out EXACTLY what calendar deadlines need to be generated based on the Georgia Civil Practice Act.

OUTPUT A STRICT JSON OBJECT THAT EXACTLY MATCHES ONE OF THE FOLLOWING SCHEMAS BASED ON WHAT HAPPENED.

IF THE DOCUMENT IS A COMPLAINT SERVED ON A DEFENDANT:
{
  "chain_type": "COMPLAINT",
  "service_date": "YYYY-MM-DD", // The date the complaint was served
  "served_with_interrogatories": boolean, // True if the complaint was accompanied by discovery interrogatories
  "service_method": "HAND" | "MAIL" | "EMAIL" 
}

IF THE DOCUMENT IS A MOTION (or response to a motion):
{
  "chain_type": "MOTIONS",
  "motion_service_date": "YYYY-MM-DD",
  "service_method": "HAND" | "MAIL" | "EMAIL",
  "motion_type": "GENERAL" | "MOTION_TO_DISMISS" | "MORE_DEFINITE_STATEMENT" | "MOTION_TO_STRIKE",
  "hearing_date": "YYYY-MM-DD" | null, // Only if a hearing is explicitly scheduled
  "filed_with_or_before_answer": boolean // True if this is a Motion to Dismiss filed before an Answer
}

IF THE DOCUMENT IS A MOTION FOR SUMMARY JUDGMENT:
{
  "chain_type": "SUMMARY_JUDGEMENT",
  "msj_service_date": "YYYY-MM-DD",
  "service_method": "HAND" | "MAIL" | "EMAIL",
  "hearing_date": "YYYY-MM-DD" | null
}

IF THE DOCUMENT IS A FINAL JUDGMENT OR COURT ORDER ENDING THE CASE/TRIAL:
{
  "chain_type": "POST_JUDGEMENT",
  "judgment_date": "YYYY-MM-DD",
  "was_jury_trial": boolean
}

IF THE DOCUMENT IS DISCOVERY (Interrogatories, Requests for Production, or Requests for Admission):
{
  "chain_type": "DISCOVERY",
  "discovery_service_date": "YYYY-MM-DD",
  "service_method": "HAND" | "MAIL" | "EMAIL",
  "discovery_type": "INTERROGATORIES" | "REQUESTS_FOR_PRODUCTION" | "REQUESTS_FOR_ADMISSION",
  "direction": "RECEIVED" | "SENT", // RECEIVED if they served us, SENT if we served them
  "complaint_service_date": "YYYY-MM-DD" | null, // ONLY if served simultaneously with the complaint
  "answer_date": "YYYY-MM-DD" | null // Try finding when the answer was filed if tracking the 6-month window
}

IF YOU CANNOT CLASSIFY IT INTO ONE OF THE ABOVE, OUTPUT:
{
  "chain_type": "UNKNOWN"
}

RULES:
- Return ONLY valid JSON. No markdown formatting, no explanations.
- Extract the service date from the email or the certificate of service in the document.
- Default `service_method` to "EMAIL" if it's an e-filing notification.
"""

def classify_legal_event_with_gemini(document_text: str) -> dict:
    api_key = _get_gemini_key()
    if not api_key:
        raise ValueError("GEMINI_API_KEY not set in environment")

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    
    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": f"{LEGAL_CLASSIFICATION_PROMPT}\n\n---\nDOCUMENT TEXT:\n{document_text[:40000]}"
                    }
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.1,
            "topP": 0.95,
            "topK": 40,
            "responseMimeType": "application/json"
        }
    }

    try:
        response = requests.post(url, json=payload, timeout=120)
        
        if response.status_code != 200:
            raise Exception(f"Gemini API error ({response.status_code}): {response.text}")

        result = response.json()
        text_response = result['candidates'][0]['content']['parts'][0]['text']
        return json.loads(text_response)
        
    except Exception as e:
        print(f"  ❌ Gemini Classification Error: {e}")
        raise

# ================================================================
# LEGACY FUNCTIONS — kept for compatibility but now use Gemini
# ================================================================

def extract_text_from_file(file_path: str) -> str:
    """
    Legacy function — now returns a placeholder since Gemini handles everything.
    The actual text extraction happens inside analyze_document_with_gemini.
    """
    # Return a non-empty string so the API doesn't reject the file
    return f"[Document will be analyzed by Gemini: {os.path.basename(file_path)}]"


def analyze_document_text(text: str) -> list:
    """
    Legacy function — no longer used directly.
    Document analysis now happens via analyze_document_with_gemini.
    """
    return []


def analyze_matter_data(matter: dict, relationships: list) -> list:
    """
    AI enrichment for matter data — not used anymore since we removed AI extras.
    """
    return []


# ================================================================
# Helper
# ================================================================

def _add_tags(tag_list: list, values: list, tag_type: str):
    """Append validated tags to the list."""
    if not values:
        return
    for val in values:
        v = str(val).strip()
        if v and len(v) >= 2:  # Allow shorter values for dates/case numbers
            tag_list.append({'type': tag_type, 'value': v})