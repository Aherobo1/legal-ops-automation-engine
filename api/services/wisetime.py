import os
import re
import requests
from urllib.parse import quote

# Firm users to exclude from tag creation
EXCLUDED_FIRM_USERS = {
    "tim guilmette",
    "bryan henderson",
    "brent quinn",
    "phil parnham",
    "phil parham",
    "javier trejo",
    "erika harris fritz",
    "nishka malik",
    "william salisbury",
    "william k. salisbury",
    "william cleveland",
    "thomas harms",
    "thomas wooldridge",
    "jazmyne josse",
    "madeline fitzgerald",
    "madline fitzgerald",
    "courtney cox",
    "courtney c. cox",
    "jenaih thomas",
    "stephanie goularte",
}

def _is_firm_user(value: str) -> bool:
    """Check if a tag value matches a firm user name (case-insensitive)."""
    if not value:
        return False
    return value.strip().lower() in EXCLUDED_FIRM_USERS

def _is_date(value: str) -> bool:
    """Check if a tag value looks like a date (to be excluded from tags)."""
    if not value:
        return False
    v = value.strip()
    # ISO date format: YYYY-MM-DD or YYYY-MM-DD HH:MM
    if re.match(r'^\d{4}-\d{2}-\d{2}(\s+\d{2}:\d{2})?$', v):
        return True
    # US date formats: MM/DD/YYYY, MM-DD-YYYY
    if re.match(r'^\d{1,2}[/-]\d{1,2}[/-]\d{2,4}$', v):
        return True
    # Written dates: January 15, 2025 or Jan 15, 2025
    if re.match(r'^(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{1,2},?\s+\d{4}$', v, re.IGNORECASE):
        return True
    # Written dates: 15 January 2025
    if re.match(r'^\d{1,2}\s+(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{4}$', v, re.IGNORECASE):
        return True
    return False

def _get_api_key():
    return os.getenv("WISETIME_API_KEY")

def _get_api_url():
    return os.getenv("WISETIME_API_URL", "https://wisetime.com/connect/api/tag")


# ================================================================
# VALIDATION
# ================================================================

def validate_tag(value: str) -> bool:
    """
    Validate a tag value before sending to WiseTime.
    Rejects:
      - empty / None
      - shorter than 3 characters
      - purely numeric (00001, 0002, 12345)
      - zero-padded numbers
    """
    if not value or not isinstance(value, str):
        return False
    v = value.strip()
    if len(v) < 3:
        return False
    if re.match(r'^\d+$', v):
        return False          # pure number
    if re.match(r'^0+\d*$', v):
        return False          # zero-padded number
    return True


# ================================================================
# WISETIME TAG LOOKUP  (check if a tag already exists)
# ================================================================

def _tag_exists(external_id: str) -> bool:
    """
    Check WiseTime to see if a tag with this externalId already exists.
    GET /tag/:externalId  →  200 = exists, 404 = does not exist.
    """
    api_key = _get_api_key()
    if not api_key:
        return False

    try:
        safe_id = quote(external_id, safe='')
        resp = requests.get(
            f"{_get_api_url()}/{safe_id}",
            headers={
                "x-api-key": api_key,
                "Content-Type": "application/json"
            },
            timeout=10
        )
        if resp.status_code == 200:
            return True
        # 404 or any other status = tag does not exist
        return False
    except Exception:
        # Network error → assume it doesn't exist, let the POST decide
        return False


# ================================================================
# WISETIME TAG CREATION  (single tag)

# ================================================================

def _create_single_tag(payload: dict) -> dict:
    """
    POST a single tag to WiseTime. Returns a result dict.
    409 = tag already exists (treated as success / skip).
    """
    api_key = _get_api_key()
    if not api_key:
        return {"success": False, "error": "WISETIME_API_KEY not set", "name": payload.get("name")}

    try:
        resp = requests.post(
            _get_api_url(),
            json=payload,
            headers={
                "x-api-key": api_key,
                "Content-Type": "application/json"
            },
            timeout=15
        )
        if resp.status_code == 409:
            print(f"     ℹ️  Already exists (409): \"{payload['name']}\"")
            return {"success": True, "exists": True, "name": payload["name"]}

        resp.raise_for_status()
        print(f"     ✅ Created: \"{payload['name']}\"")
        return {"success": True, "exists": False, "name": payload["name"]}

    except Exception as e:
        print(f"     ❌ Failed: \"{payload['name']}\" — {e}")
        return {"success": False, "error": str(e), "name": payload["name"]}


# ================================================================
# MAIN ENTRY: Create tags with check-before-create
# ================================================================

def create_wisetime_tags(matter_id, matter_name: str, tags: list, document_id: str = None, filename: str = None) -> list:
    """
    Create INDIVIDUAL WiseTime tags for each extracted entity.

    Flow:
      0. CHECK if the first valid tag already exists in WiseTime
         → if yes → skip ALL tag creation (matter already synced)
      1. Validate (reject numeric-only, too short, etc.)
      2. Deduplicate within this batch
      3. CHECK if the tag already exists in WiseTime (GET by externalId)
         → if it exists  → skip, do NOT re-create
         → if it doesn't → POST to create it
      4. Return results list

    Parameters
    ----------
    matter_id   : Clio matter ID (used in externalId to scope tags)
    matter_name : Human readable matter name (for descriptions)
    tags        : List of dicts with at least 'type' and 'value' keys.
                  Optional: 'description', 'externalId'
    document_id : Optional document ID
    filename    : Optional filename of the uploaded document

    Returns
    -------
    List of result dicts (one per tag).
    """
    if not tags:
        return []

    if not _get_api_key():
        print("  ❌ WISETIME_API_KEY not set — cannot sync tags")
        return [{"success": False, "error": "WISETIME_API_KEY not set"}]

    # --- CHECK if first valid tag exists → matter already synced ---
    for tag in tags:
        value = tag.get('value', '').strip()
        if validate_tag(value):
            first_ext_id = f"clio-{tag.get('type', 'tag').lower().replace(' ', '-')}-{value.lower().replace(' ', '-')}-{matter_id}"
            if _tag_exists(first_ext_id):
                print(f"  ℹ️  Matter {matter_id} already synced — skipping all tags")
                return [{"success": True, "skipped": True, "reason": "matter_already_synced"}]
            break

    results = []
    seen = set()

    for tag in tags:
        value = tag.get('value', '').strip()

        # --- Validate ---
        if not validate_tag(value):
            print(f"     ⚠️  Skipped invalid: \"{value}\"")
            results.append({"name": value, "skipped": True, "reason": "invalid"})
            continue

        # --- Skip firm users ---
        if _is_firm_user(value):
            print(f"     ⚠️  Skipped firm user: \"{value}\"")
            results.append({"name": value, "skipped": True, "reason": "firm_user"})
            continue

        # --- Skip dates ---
        if _is_date(value):
            print(f"     ⚠️  Skipped date: \"{value}\"")
            results.append({"name": value, "skipped": True, "reason": "date"})
            continue

        # --- Deduplicate within batch ---
        key = value.lower()
        if key in seen:
            results.append({"name": value, "skipped": True, "reason": "duplicate_in_batch"})
            continue
        seen.add(key)

        # --- Build externalId & payload ---
        external_id = tag.get(
            'externalId',
            f"clio-{tag.get('type', 'tag').lower().replace(' ', '-')}-"
            f"{value.lower().replace(' ', '-')}-{matter_id}"
        )
        description = tag.get(
            'description',
            f"{tag.get('type', 'Tag')}"
        )

        # Keywords: only unique identifiers (no generic terms like "plaintiff", "defendant")
        additional_keywords = []
        
        # Add matter_id if valid
        if matter_id and len(str(matter_id).strip()) > 2:
            additional_keywords.append(matter_id)
        
        # Add matter_name if valid
        if matter_name and len(str(matter_name).strip()) > 2:
            additional_keywords.append(matter_name)
        
        # Add document_id if valid
        if document_id and len(str(document_id).strip()) > 2:
            additional_keywords.append(document_id)

        # Add contact info if provided and valid
        phone = tag.get('phone')
        if phone and len(str(phone).strip()) > 2:
            additional_keywords.append(phone)
        
        email = tag.get('email')
        if email and len(str(email).strip()) > 2:
            additional_keywords.append(email)
        
        address = tag.get('address')
        if address and len(str(address).strip()) > 2:
            additional_keywords.append(address)
        
        # Add document filename if provided and valid
        if filename and len(str(filename).strip()) > 2:
            additional_keywords.append(filename)

        # Format tag name as: "{Name} {MatterID}" (role/type goes in description)
        tag_type = tag.get('type', 'Tag')
        formatted_name = f"{value}"

        payload = {
            "name": formatted_name,
            "description": description,
            "externalId": external_id,
            "additionalKeywords": additional_keywords
        }

        # --- CHECK if tag already exists in WiseTime ---
        if _tag_exists(external_id):
            print(f"     ℹ️  Already in WiseTime: \"{value}\" — skipping")
            results.append({"name": value, "success": True, "exists": True, "action": "skipped"})
            continue

        # --- Does not exist → create it ---
        result = _create_single_tag(payload)
        result["action"] = "created" if result.get("success") and not result.get("exists") else "failed"
        results.append(result)

    # --- Summary ---
    created  = sum(1 for r in results if r.get("action") == "created")
    existed  = sum(1 for r in results if r.get("exists"))
    skipped  = sum(1 for r in results if r.get("skipped"))
    failed   = sum(1 for r in results if r.get("action") == "failed")
    print(f"\n  📊 WiseTime sync: {created} created, {existed} already existed, {skipped} skipped, {failed} failed")

    return results