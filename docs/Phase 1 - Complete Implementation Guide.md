# 📘 PHASE 1: REVENUE GUARDIAN - COMPLETE IMPLEMENTATION GUIDE
## Step-by-Step Technical Walkthrough for AI Engineer

---

## 🎯 WHAT ARE WE BUILDING?

**Goal:** Automatically track attorney time and sync it to billing software.

**The Problem We're Solving:**
- Attorneys forget to log their time → Firm loses 10-30% of billable revenue
- WiseTime can track computer activity, but it needs "tags" to know which case you're working on
- Currently, someone has to manually create tags for each case (10-15 min per case × 100+ cases = nightmare)
- We're automating the tag creation so WiseTime "just works"

**End Result:**
1. Attorney works on documents, emails, browser
2. WiseTime automatically recognizes which case they're working on (via tags)
3. At end of day, attorney reviews AI-generated time summary
4. One click → time entries posted to Clio billing system

---

## 🏗️ SYSTEM ARCHITECTURE

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           PHASE 1 ARCHITECTURE                               │
└─────────────────────────────────────────────────────────────────────────────┘

STEP 1: New case/document in Clio triggers the flow
┌──────────────────┐
│      CLIO        │
│  (Case Mgmt)     │──────┐
│                  │      │
│ • New matter     │      │  Webhook/Trigger
│ • New document   │      │
│ • New contact    │      ▼
└──────────────────┘  ┌──────────────────┐
                      │    MAKE.COM      │
                      │  (Automation)    │
                      │                  │
                      │ • Receives event │
                      │ • Fetches data   │
                      │ • Calls AI       │
                      └────────┬─────────┘
                               │
STEP 2: AI extracts entities   │
                               ▼
                      ┌──────────────────┐
                      │   OPENAI/CLAUDE  │
                      │   (AI Analysis)  │
                      │                  │
                      │ • Read document  │
                      │ • Extract names  │
                      │ • Extract numbers│
                      │ • Return JSON    │
                      └────────┬─────────┘
                               │
STEP 3: Store tags             │
                               ▼
                      ┌──────────────────┐
                      │    AIRTABLE      │
                      │  (Tag Database)  │
                      │                  │
                      │ • Matter ID      │
                      │ • Tag type       │
                      │ • Tag value      │
                      └────────┬─────────┘
                               │
STEP 4: Sync to WiseTime       │
                               ▼
                      ┌──────────────────┐
                      │    WISETIME      │
                      │ (Time Tracking)  │
                      │                  │
                      │ • Receives tags  │
                      │ • Monitors work  │
                      │ • Matches tags   │
                      └────────┬─────────┘
                               │
STEP 5: Post to billing        │
                               ▼
                      ┌──────────────────┐
                      │      CLIO        │
                      │   (Billing)      │
                      │                  │
                      │ • Time entries   │
                      │ • Descriptions   │
                      │ • Billing codes  │
                      └──────────────────┘
```

---

## 📋 STEP-BY-STEP IMPLEMENTATION

### STEP 1: SET UP ACCOUNTS & ACCESS

**What you need:**

| Account | Who Creates | What You Get |
|---------|-------------|--------------|
| **Clio** | Client (Bryan) | Admin login + API credentials |
| **WiseTime** | Client (Bryan) | Admin login + API key |
| **Make.com** | Client (Bryan) | Account access |
| **Airtable** | You (MKD) | Create free account |
| **OpenAI** | You (MKD) | API key with billing |

**Action Items:**
1. Email Courtney to request Clio admin account
2. Email Courtney to request WiseTime account
3. Confirm Bryan created Make.com account
4. Create Airtable account at https://airtable.com
5. Get OpenAI API key at https://platform.openai.com

---

### STEP 2: UNDERSTAND THE DATA STRUCTURE

**In Clio, a "Matter" (case) has:**
```
Matter
├── Matter ID (e.g., "590")
├── Matter Name (e.g., "590 Holdings")
├── Client Name (e.g., "Jason Brooks")
├── Matter Type (e.g., "Foreclosure")
├── Contacts
│   ├── Plaintiff(s)
│   ├── Defendant(s)
│   ├── Opposing Counsel
│   └── Witnesses
└── Documents
    ├── Engagement Letter
    ├── Complaint
    ├── Motions
    └── Correspondence
```

**Tags we need to create for WiseTime:**
```
For Matter "590 Holdings":
├── "590" (Matter ID)
├── "590 Holdings" (Matter Name)
├── "Jason Brooks" (Client Name)
├── "Foreclosure" (Matter Type)
├── [All plaintiff names]
├── [All defendant names]
├── [All opposing counsel names]
└── [Court case number from documents]
```

**Why these tags?**
- WiseTime scans everything on the computer for these keywords
- If an attorney types "Jason Brooks" in an email, WiseTime knows → this is 590 Holdings case
- If they open a document with "590" in the filename → 590 Holdings case

---

### STEP 3: CREATE AIRTABLE DATABASE

**Create a new Airtable Base called "GH Law Tags"**

**Table 1: Matters**
| Field | Type | Example |
|-------|------|---------|
| Matter_ID | Text (Primary) | "590" |
| Matter_Name | Text | "590 Holdings" |
| Client_Name | Text | "Jason Brooks" |
| Matter_Type | Single Select | "Foreclosure" |
| Clio_Matter_ID | Text | "abc123xyz" |
| Created_Date | Date | 2026-01-20 |
| Tags_Synced | Checkbox | ✓ |

**Table 2: Tags**
| Field | Type | Example |
|-------|------|---------|
| Tag_ID | Auto Number | 1 |
| Matter_ID | Link to Matters | "590" |
| Tag_Type | Single Select | "CLIENT_NAME" |
| Tag_Value | Text | "Jason Brooks" |
| WiseTime_Synced | Checkbox | ✓ |
| Created_Date | Date | 2026-01-20 |

**Tag Types (Single Select Options):**
- MATTER_ID
- MATTER_NAME
- CLIENT_NAME
- PLAINTIFF
- DEFENDANT
- OPPOSING_COUNSEL
- CASE_NUMBER
- MATTER_TYPE

---

### STEP 4: SET UP MAKE.COM SCENARIO #1 - NEW MATTER TRIGGER

**Scenario Name:** "New Clio Matter → Create Tags"

**Trigger:** When a new matter is created in Clio

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   CLIO      │───▶│   MAKE.COM  │───▶│  AIRTABLE   │───▶│  WISETIME   │
│ New Matter  │    │  Transform  │    │ Store Tags  │    │ Create Tags │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
```

**Make.com Modules to Use:**

1. **Module 1: Clio - Watch Matters** (or HTTP Webhook if no native module)
   - Trigger: New matter created
   - Get: Matter ID, Name, Client, Type

2. **Module 2: Airtable - Create Record (Matters table)**
   - Input: Matter data from Clio
   - Create: New matter record

3. **Module 3: Airtable - Create Records (Tags table)**
   - Create tag for Matter ID
   - Create tag for Matter Name
   - Create tag for Client Name
   - Create tag for Matter Type

4. **Module 4: WiseTime - Create Tags** (HTTP Request if no native module)
   - POST each tag to WiseTime API
   - Link tag to matter

**Pseudocode:**
```javascript
// When Clio creates new matter
onNewMatter(matter) {
  // Save to Airtable
  airtable.create("Matters", {
    Matter_ID: matter.display_number,
    Matter_Name: matter.description,
    Client_Name: matter.client.name,
    Matter_Type: matter.practice_area,
    Clio_Matter_ID: matter.id
  });
  
  // Create tags
  const tags = [
    { type: "MATTER_ID", value: matter.display_number },
    { type: "MATTER_NAME", value: matter.description },
    { type: "CLIENT_NAME", value: matter.client.name },
    { type: "MATTER_TYPE", value: matter.practice_area }
  ];
  
  for (const tag of tags) {
    // Save to Airtable
    airtable.create("Tags", {
      Matter_ID: matter.display_number,
      Tag_Type: tag.type,
      Tag_Value: tag.value
    });
    
    // Sync to WiseTime
    wisetime.createTag({
      name: tag.value,
      matter_id: matter.display_number
    });
  }
}
```

---

### STEP 5: SET UP MAKE.COM SCENARIO #2 - DOCUMENT UPLOAD TRIGGER

**Scenario Name:** "New Clio Document → Extract & Create Tags"

**This is the smart part!** When a document is uploaded, AI reads it and extracts names, case numbers, etc.

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   CLIO      │───▶│   MAKE.COM  │───▶│   OPENAI    │───▶│  AIRTABLE   │───▶│  WISETIME   │
│ New Doc     │    │ Get Content │    │ Extract     │    │ Store Tags  │    │ Create Tags │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
```

**Make.com Modules:**

1. **Module 1: Clio - Watch Documents** (or Webhook)
   - Trigger: New document uploaded
   - Get: Document ID, Matter ID, Document URL

2. **Module 2: Clio - Download Document**
   - Download the actual file content

3. **Module 3: OpenAI - Chat Completion**
   - Send document text to AI
   - Use extraction prompt (see below)

4. **Module 4: JSON Parser**
   - Parse AI response into structured data

5. **Module 5: Iterator**
   - Loop through extracted entities

6. **Module 6: Airtable - Create Record**
   - Save each tag

7. **Module 7: WiseTime - Create Tag**
   - Sync each tag to WiseTime

**AI Extraction Prompt:**
```
You are a legal document analyzer. Extract the following information from this legal document and return as JSON:

{
  "case_number": "the court case number if present (e.g., 2024-CV-12345)",
  "plaintiffs": ["list of plaintiff names"],
  "defendants": ["list of defendant names"],
  "opposing_counsel": ["list of opposing attorney names and their firms"],
  "judge": "judge name if mentioned",
  "court": "court name if mentioned",
  "key_dates": [{"date": "YYYY-MM-DD", "description": "what this date is for"}],
  "document_type": "complaint/motion/order/correspondence/other"
}

If any field is not found in the document, use null or empty array.

DOCUMENT TEXT:
{document_content}
```

**Example AI Response:**
```json
{
  "case_number": "2024-CV-98765",
  "plaintiffs": ["Jason Brooks", "Brooks Family Trust"],
  "defendants": ["ABC Corporation", "John Smith"],
  "opposing_counsel": ["Sarah Johnson, Johnson & Associates"],
  "judge": "Hon. Robert Williams",
  "court": "Superior Court of Fulton County",
  "key_dates": [
    {"date": "2024-01-15", "description": "Complaint filed"}
  ],
  "document_type": "complaint"
}
```

**Processing the AI Response:**
```javascript
// Parse AI response
const extracted = JSON.parse(aiResponse);
const matter_id = document.matter_id;

// Create tags for each extracted entity
if (extracted.case_number) {
  createTag(matter_id, "CASE_NUMBER", extracted.case_number);
}

for (const plaintiff of extracted.plaintiffs) {
  createTag(matter_id, "PLAINTIFF", plaintiff);
}

for (const defendant of extracted.defendants) {
  createTag(matter_id, "DEFENDANT", defendant);
}

for (const counsel of extracted.opposing_counsel) {
  createTag(matter_id, "OPPOSING_COUNSEL", counsel);
}
```

---

### STEP 6: SET UP WISETIME API INTEGRATION

**WiseTime API Basics:**

If WiseTime has a Make.com module, use it. If not, use HTTP Request module.

**Create Tag API Call:**
```
POST https://api.wisetime.com/v1/tags
Headers:
  Authorization: Bearer {API_KEY}
  Content-Type: application/json

Body:
{
  "name": "Jason Brooks",
  "description": "Client for matter 590",
  "external_id": "590_CLIENT_JasonBrooks"
}
```

**Link Tag to Matter:**
```
POST https://api.wisetime.com/v1/tags/{tag_id}/matters
Headers:
  Authorization: Bearer {API_KEY}
  Content-Type: application/json

Body:
{
  "matter_id": "590",
  "matter_name": "590 Holdings"
}
```

**Note:** Check WiseTime API documentation for exact endpoints. This is a template.

---

### STEP 7: HANDLE CALENDAR TIME TRACKING (BONUS)

**Problem:** WiseTime can't track meetings/calls because nothing happens on computer.

**Solution:** Calendar events with proper naming will match tags.

**Calendar Naming Convention:**
```
{Matter_ID} - {Event Type} - {Description}

Examples:
590 - CALL - Client discussion with Jason Brooks
590 - MEETING - Strategy session
SHINE - HEARING - Motion to Compel
```

**How it works:**
1. Calendar event has "590" in title
2. WiseTime sees user viewing calendar or in a meeting
3. WiseTime matches "590" to the tag
4. Time automatically associated with that matter

**Make.com Scenario (Optional Enhancement):**
```
Outlook Calendar Event Created
        ↓
Parse event title for Matter ID
        ↓
Create time entry in Clio for event duration
```

---

### STEP 8: TESTING PLAN

**Test Case 1: New Matter**
1. Create new matter in Clio called "TEST123 - Test Case"
2. Verify Make.com triggers
3. Verify Airtable record created
4. Verify WiseTime tag created
5. Open a document with "TEST123" in the name
6. Verify WiseTime recognizes and tracks time

**Test Case 2: Document Upload**
1. Upload a sample complaint to TEST123 matter
2. Verify Make.com triggers
3. Verify AI extracts entities
4. Verify new tags created in Airtable
5. Verify tags synced to WiseTime

**Test Case 3: Time Posting**
1. Work on TEST123 matter for 15 minutes
2. Open WiseTime dashboard
3. Verify time was tracked against TEST123
4. Review AI-generated description
5. Click to post to Clio
6. Verify time entry appears in Clio

---

### STEP 9: BULK IMPORT EXISTING CASES

**Problem:** Client has 100+ existing cases that need tags.

**Solution:** One-time bulk import script

**Approach:**
1. Export all matters from Clio (API or CSV)
2. For each matter:
   - Create Airtable record
   - Create basic tags (ID, Name, Client, Type)
   - Sync to WiseTime
3. Document tags will be created over time as attorneys work

**Make.com Bulk Scenario:**
```
Manual Trigger (Run Once)
        ↓
Clio - List All Matters
        ↓
Iterator - Loop through each
        ↓
Airtable - Create Record
        ↓
WiseTime - Create Tags
```

---

## 🔧 TROUBLESHOOTING GUIDE

| Problem | Cause | Solution |
|---------|-------|----------|
| Make.com doesn't trigger | No Clio webhook | Set up polling (check every 5 min) |
| AI extracts wrong info | Poor prompt | Refine prompt, add examples |
| Tags not appearing in WiseTime | API auth issue | Check API key, permissions |
| Duplicate tags | No dedup check | Add Airtable lookup before create |
| Large documents fail | Token limit | Chunk document or use summary |

---

## 📊 SUCCESS METRICS

| Metric | Target | How to Measure |
|--------|--------|----------------|
| Tags auto-created | 100% of new matters | Airtable count vs Clio count |
| Time capture rate | Recover 20% lost time | Compare billing before/after |
| Manual tag creation | 0 (eliminated) | User feedback |
| Sync latency | < 5 minutes | Timestamp comparison |

---

## 💰 COST BREAKDOWN

| Service | Cost | Notes |
|---------|------|-------|
| Make.com | ~$9-16/month | Pro plan for webhooks |
| Airtable | Free | Free tier sufficient |
| OpenAI API | ~$5-20/month | Depends on document volume |
| WiseTime | Client pays | Already have |
| Clio | Client pays | Already have |

**Total MKD Infrastructure Cost:** ~$15-35/month

---

## 📅 IMPLEMENTATION TIMELINE

| Day | Task |
|-----|------|
| **Day 1** | Set up accounts, get API access |
| **Day 2** | Create Airtable schema, test connections |
| **Day 3** | Build Make.com Scenario #1 (New Matter) |
| **Day 4** | Build Make.com Scenario #2 (Document Upload) |
| **Day 5** | Test with sample data |
| **Day 6** | Bulk import existing matters |
| **Day 7** | Training with Bryan, go live |
| **Week 2** | Monitor, fix issues, refine AI prompts |

---

## 🎓 HOW TO EXPLAIN THIS TO SOMEONE ELSE

**Simple Explanation:**

> "We're building an automatic tagging system. When a lawyer creates a new case or uploads a document, our system reads it, figures out all the important names and numbers, and tells WiseTime what to look for. Then WiseTime can automatically track time on that case without anyone manually setting it up."

**Technical Explanation:**

> "We use Make.com as middleware to connect Clio (case management) with WiseTime (time tracking). When events occur in Clio, Make.com triggers a workflow that uses OpenAI to extract entities from documents, stores them in Airtable, and syncs them to WiseTime via API. This eliminates manual tag configuration."

**Business Explanation:**

> "Law firms lose 10-30% of revenue because attorneys forget to log time. We automate the setup so the time tracking software always knows which case someone is working on. Result: more captured billable hours, less admin work."

---

*Document Created: January 20, 2026*
*Author: AI Engineer - MKD Projects*
*Version: 1.0*
