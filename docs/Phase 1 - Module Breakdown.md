# 📋 PHASE 1 AUTOMATION - COMPLETE BREAKDOWN

**Updated:** January 26, 2026 - Now with 3 WiseTime tags for maximum coverage

## Overview: What This Automation Does

When a **new matter (case) is created in Clio**, the automation:
1. Detects the new matter
2. Uses AI to classify the practice area
3. Stores all data in Airtable
4. Creates **THREE tags** in WiseTime for automatic time tracking

---

## CURRENT SCOPE

| Event Type | Status |
|------------|--------|
| New Matter | ✅ Implemented |
| New Document | ❌ Future Phase |
| New Contact | ❌ Future Phase |

---

## MODULE-BY-MODULE BREAKDOWN

---

### 🔷 MODULE 1: Clio - Watch Matters (TRIGGER)

| Property | Value |
|----------|-------|
| **App** | Clio Manage (Legal Case Management) |
| **Type** | Webhook Trigger |
| **When it fires** | Every time a NEW matter is created in Clio |

**What it does:**
- Listens for new matters created in Clio
- When a new matter is created, it captures all the matter data

**What it returns:**
```json
{
  "data": {
    "id": 1874755285,
    "description": "Property Dispute",
    "client": {
      "name": "John.00001"
    }
  }
}
```

**Why it matters:**
- This is the starting point - nothing happens without this trigger
- The Matter ID, Matter Name, and Client Name are used by ALL subsequent modules

---

### 🔷 MODULE 2: OpenAI - Create Completion (AI ANALYSIS)

| Property | Value |
|----------|-------|
| **App** | OpenAI (GPT-4o-mini) |
| **Type** | API Call |
| **Model** | gpt-4o-mini |
| **Temperature** | 0.3 (more deterministic/consistent) |

**What it does:**
- Takes the matter information from Module 1
- Asks AI to classify the legal practice area

**Input (Prompt sent to AI):**
```
System: You are a legal assistant for a law firm's time tracking system. 
Analyze the matter information and generate a practice area classification.
Output ONLY a 1-sentence summary of the legal practice area involved.

User: 
Matter Name: Property Dispute
Client Name: John.00001
Matter ID: 1874755285
```

**What it returns:**
```json
{
  "choices": [
    {
      "message": {
        "content": "Real Estate - Property Dispute"
      }
    }
  ]
}
```

**Why it matters:**
- Automatically categorizes cases without manual input
- This classification is stored in Airtable for reporting
- It's also included in the WiseTime tag description for context

---

### 🔷 MODULE 3: Airtable - Create Record (DATA STORAGE)

| Property | Value |
|----------|-------|
| **App** | Airtable |
| **Base** | Legal Automation Hub |
| **Table** | Table 1 |
| **Type** | Create new record |

**What it does:**
- Creates a new row in Airtable with all the matter data
- Stores the AI analysis for tracking/reporting

**Input (Field Mappings):**

| Airtable Field | Source | Example Value |
|----------------|--------|---------------|
| Matter Name | `{{1.data.description}}` | "Property Dispute" |
| Matter ID | `{{1.data.id}}` | 1874755285 |
| Client Name | `{{1.data.client.name}}` | "John.00001" |
| AI Analysis | `{{2.choices[].message.content}}` | "Real Estate - Property Dispute" |
| WiseTime Tag | `{{1.data.client.name}} - {{1.data.description}}` | "John.00001 - Property Dispute" |

**What it returns:**
```json
{
  "id": "rec123abc",
  "createdTime": "2026-01-26T10:30:00.000Z",
  "Matter Name": "Property Dispute",
  "Matter ID": 1874755285,
  "Client Name": "John.00001",
  "AI Analysis": "Real Estate - Property Dispute",
  "WiseTime Tag": "John.00001 - Property Dispute"
}
```

**Why it matters:**
- Creates a central database of all matters
- Can be used for reporting, dashboards, auditing
- Links Clio data with AI analysis in one place

---

### 🔷 MODULE 4: HTTP - WiseTime Tag 1 (MATTER ID TAG)

| Property | Value |
|----------|-------|
| **App** | WiseTime (via HTTP API) |
| **Endpoint** | `https://wisetime.com/connect/api/tag` |
| **Method** | POST |
| **Auth** | API Key in header |

**What it does:**
- Creates a WiseTime tag using the **Matter ID** as the tag name
- This is a unique, numeric identifier that will NEVER have false positives

**API Request:**
```json
{
  "name": "1874755285",
  "description": "Matter ID Tag | John.00001 - Property Dispute | Practice Area: Real Estate - Property Dispute | Auto-created from Clio",
  "externalId": "clio-matter-id-1874755285"
}
```

**What it returns:**
```json
{
  "statusCode": 200,
  "data": {
    "id": "tag-abc123",
    "name": "1874755285",
    "externalId": "clio-matter-id-1874755285"
  }
}
```

**When WiseTime matches this tag:**
- File names containing the Matter ID: `1874755285 - Case Documents.zip`
- Emails with Matter ID in subject: `RE: Matter #1874755285 Update`
- Folder names: `C:\Cases\1874755285\`

| Benefit | Explanation |
|---------|-------------|
| **Unique** | Matter ID is unique - no two matters share the same ID |
| **Zero false positives** | Won't accidentally match the wrong client |
| **Fallback** | If other tags fail to match, this always works |

---

### 🔷 MODULE 5: HTTP - WiseTime Tag 2 (COMPOUND TAG)

| Property | Value |
|----------|-------|
| **App** | WiseTime (via HTTP API) |
| **Endpoint** | `https://wisetime.com/connect/api/tag` |
| **Method** | POST |
| **Auth** | API Key in header |

**What it does:**
- Creates a WiseTime tag using **Client Name + Matter Name**
- This has a high match rate for real documents

**API Request:**
```json
{
  "name": "John.00001 - Property Dispute",
  "description": "Compound Tag (Client + Matter) | Practice Area: Real Estate - Property Dispute | Auto-created from Clio | Matter ID: 1874755285",
  "externalId": "clio-matter-compound-1874755285"
}
```

**What it returns:**
```json
{
  "statusCode": 200,
  "data": {
    "id": "tag-xyz789",
    "name": "John.00001 - Property Dispute",
    "externalId": "clio-matter-compound-1874755285"
  }
}
```

**When WiseTime matches this tag:**
- Documents: `John.00001 - Property Dispute Agreement.docx`
- Emails: `RE: John Property Dispute - Settlement Offer`
- Any file with the client and matter name together

| Benefit | Explanation |
|---------|-------------|
| **High match rate** | Matches how lawyers actually name documents |
| **Human readable** | Easy to identify in WiseTime dashboard |
| **Low false positives** | Compound name is specific |

---

### 🔷 MODULE 6: HTTP - WiseTime Tag 3 (CLIENT NAME TAG) ⭐ NEW

| Property | Value |
|----------|-------|
| **App** | WiseTime (via HTTP API) |
| **Endpoint** | `https://wisetime.com/connect/api/tag` |
| **Method** | POST |
| **Auth** | API Key in header |

**What it does:**
- Creates a WiseTime tag using **just the Client Name**
- This matches when the Clio browser window is open!

**API Request:**
```json
{
  "name": "John.00001",
  "description": "Client Name Tag (for Clio window matching) | Matter: Property Dispute | Practice Area: Real Estate - Property Dispute | Auto-created from Clio | Matter ID: 1874755285",
  "externalId": "clio-client-1874755285"
}
```

**What it returns:**
```json
{
  "statusCode": 200,
  "data": {
    "id": "tag-def456",
    "name": "John.00001",
    "externalId": "clio-client-1874755285"
  }
}
```

**When WiseTime matches this tag:**
- **Clio browser window:** Window title shows "John.00001 - Property Dispute | Clio"
- Browser tabs with client name
- Any window containing the client name

| Benefit | Explanation |
|---------|-------------|
| **Clio window matching** | Tracks time when browsing matters in Clio |
| **Shorter tag** | More likely to appear in window titles |
| **Browser tab matching** | Works with partial window titles |

---

## WHY THREE TAGS?

| Scenario | Tag 1 (ID) | Tag 2 (Compound) | Tag 3 (Client) |
|----------|------------|------------------|----------------|
| File: `1874755285 - Notes.docx` | ✅ | ❌ | ❌ |
| File: `John.00001 - Property Agreement.docx` | ❌ | ✅ | ✅ |
| **Clio window open:** `John.00001 | Clio` | ❌ | ❌ | ✅ |
| File: `Property Dispute Summary.pdf` | ❌ | ❌ | ❌ |

**Result:** Maximum coverage across all work scenarios!

---

## VISUAL FLOW

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           CLIO MANAGE                                    │
│                     (Legal Case Management)                              │
│                                                                          │
│  Attorney creates new matter:                                            │
│  • Client: John.00001                                                    │
│  • Matter: Property Dispute                                              │
│  • ID: 1874755285                                                        │
└────────────────────────────────┬────────────────────────────────────────┘
                                 │
                                 ▼ Webhook fires
┌─────────────────────────────────────────────────────────────────────────┐
│                         MODULE 1: CLIO TRIGGER                           │
│                                                                          │
│  Captures: id, description, client.name                                  │
└────────────────────────────────┬────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         MODULE 2: OPENAI                                 │
│                                                                          │
│  Input: "Matter: Property Dispute, Client: John.00001"                   │
│  Output: "Real Estate - Property Dispute"                                │
└────────────────────────────────┬────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         MODULE 3: AIRTABLE                               │
│                                                                          │
│  Creates row with all matter data + AI analysis                          │
└────────────────────────────────┬────────────────────────────────────────┘
                                 │
              ┌──────────────────┼──────────────────┐
              ▼                  ▼                  ▼
┌─────────────────────┐ ┌─────────────────────┐ ┌─────────────────────┐
│  MODULE 4: TAG 1    │ │  MODULE 5: TAG 2    │ │  MODULE 6: TAG 3    │
│                     │ │                     │ │                     │
│  Name: "1874755285" │ │  Name: "John.00001  │ │  Name: "John.00001" │
│                     │ │  - Property Dispute"│ │                     │
│  Purpose:           │ │  Purpose:           │ │  Purpose:           │
│  Unique ID match    │ │  Document names     │ │  CLIO WINDOWS       │
│                     │ │                     │ │                     │
│  Risk: ZERO         │ │  Risk: LOW          │ │  Risk: MEDIUM       │
└─────────────────────┘ └─────────────────────┘ └─────────────────────┘
              │                  │                  │
              └──────────────────┼──────────────────┘
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                           WISETIME                                       │
│                     (Time Tracking App)                                  │
│                                                                          │
│  Now watches for ANY of these:                                           │
│  • Windows/files containing "1874755285"                                 │
│  • Windows/files containing "John.00001 - Property Dispute"              │
│  • Windows/files containing "John.00001" (CLIO BROWSER!)                 │
│                                                                          │
│  When matched → Time is automatically tracked to this matter!            │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## SUMMARY TABLE

| Module | App | Input | Output | Purpose |
|--------|-----|-------|--------|---------|
| 1 | Clio | (Trigger) | Matter data | Detect new matters |
| 2 | OpenAI | Matter info | Practice area | AI categorization |
| 3 | Airtable | All above | New record | Store data for reporting |
| 4 | WiseTime | Matter ID | Tag 1 | Unique tag (zero false positives) |
| 5 | WiseTime | Client + Matter | Tag 2 | Document name matching |
| 6 | WiseTime | Client Name | Tag 3 | **Clio window matching** |

---

## APPS CONNECTED

| App | Purpose | Connection Type |
|-----|---------|-----------------|
| **Clio Manage** | Source of truth for matters/cases | OAuth + Webhook |
| **OpenAI** | AI analysis of practice areas | API Key |
| **Airtable** | Data storage and reporting | OAuth |
| **WiseTime** | Automatic time tracking | API Key |

---

## END RESULT

When an attorney at the firm:
1. Creates a new matter "John.00001 - Property Dispute" in Clio
2. **Three tags are automatically created in WiseTime**
3. Time is tracked when they:
   - 📂 Open files with the Matter ID
   - 📄 Work on documents with client + matter name
   - 🌐 **Browse the matter in Clio** (NEW!)

**Benefits:**
- ✅ No manual tagging
- ✅ No forgotten billable hours
- ✅ No wrong-client billing
- ✅ AI-powered practice area classification
- ✅ Central database in Airtable for reporting
- ✅ **Clio browser time is now tracked!**

---

## TAG COVERAGE COMPARISON

### Before (2 Tags)
| Scenario | Tracked? |
|----------|----------|
| Working on documents | ✅ Yes |
| Clio browser open | ❌ **No** |

### After (3 Tags)
| Scenario | Tracked? |
|----------|----------|
| Working on documents | ✅ Yes |
| Clio browser open | ✅ **Yes!** |

---

*Document Updated: January 26, 2026*
*Phase 1 - Clio to WiseTime Tag Automation (3-Tag Version)*
