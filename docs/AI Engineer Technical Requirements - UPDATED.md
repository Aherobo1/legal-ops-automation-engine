# 🔧 UPDATED AI ENGINEER TECHNICAL REQUIREMENTS
## Post-Discovery Call - January 20, 2026

---

## 🎯 REVISED ARCHITECTURE

Based on the discovery call, here's the updated technical approach:

### Phase 1: Time Tracking - Make.com Integration

```
┌─────────────────────────────────────────────────────────────────────┐
│                         PHASE 1 ARCHITECTURE                        │
└─────────────────────────────────────────────────────────────────────┘

┌──────────┐    ┌──────────┐    ┌─────────┐    ┌──────────┐    ┌──────────┐
│  CLIO    │───▶│ WEBHOOK  │───▶│ MAKE.COM│───▶│    AI    │───▶│ AIRTABLE │
│(Document │    │ TRIGGER  │    │         │    │(Extract  │    │  (Tags   │
│ Upload)  │    │          │    │         │    │  Tags)   │    │  Store)  │
└──────────┘    └──────────┘    └─────────┘    └──────────┘    └──────────┘
                                                                     │
                                                                     ▼
┌──────────┐    ┌──────────┐    ┌─────────┐    ┌──────────┐    ┌──────────┐
│  CLIO    │◀───│ MAKE.COM │◀───│WISETIME │◀───│ MAKE.COM │◀───│ AIRTABLE │
│(Time     │    │(Post     │    │(Track + │    │(Push     │    │  (Tags)  │
│ Entry)   │    │ Entry)   │    │ Match)  │    │  Tags)   │    │          │
└──────────┘    └──────────┘    └─────────┘    └──────────┘    └──────────┘
```

### Key Technical Decisions:

| Decision | Choice | Rationale |
|----------|--------|-----------|
| **Backend** | None (serverless) | No server maintenance for client |
| **Middleware** | Make.com | Client already needs account |
| **Tag Storage** | Airtable | Easy to query, no database setup |
| **Fallback** | Vercel (serverless functions) | If Make.com can't handle complexity |
| **AI Provider** | OpenAI/Claude via Make.com | For document analysis & tag extraction |

---

## 📋 PHASE 1: DETAILED REQUIREMENTS

### 1. Tag Auto-Creation System

**Trigger Events:**
- New matter created in Clio
- New document uploaded to Clio matter
- New contact added to matter

**Tags to Extract/Create:**

| Tag Type | Source | Example |
|----------|--------|---------|
| Client Name | Clio matter dashboard | "Jason Brooks" |
| Case Name | Clio matter name | "590 Holdings" |
| Matter Number | Clio internal ID | "590" |
| Court Case Number | Uploaded documents | "2024-CV-12345" |
| Plaintiff Names | Uploaded complaint/documents | "Tyrone Pool" |
| Defendant Names | Uploaded complaint/documents | "ABC Corporation" |
| Opposing Counsel | Uploaded documents/contacts | "Courtney Cox" |
| Matter Type | Clio matter type field | "Foreclosure", "Racketeering" |

**Tag Format Standard:**
```
{MatterID}_{TagType}_{Value}
Example: 590_CLIENT_JasonBrooks
Example: 590_OPPOSING_CourtneyCox
Example: 590_CASENO_2024CV12345
```

### 2. Document Analysis Flow

```python
# Pseudo-code for document analysis

def on_document_upload(document, matter_id):
    # 1. Extract text from document
    text = extract_text(document)
    
    # 2. Use AI to identify key entities
    entities = ai_extract_entities(text, prompt="""
        Extract the following from this legal document:
        - All person names (identify if plaintiff, defendant, attorney, witness)
        - Case numbers
        - Court names
        - Key dates
        - Matter type indicators
        Return as structured JSON.
    """)
    
    # 3. Create tags in Airtable
    for entity in entities:
        create_tag(matter_id, entity.type, entity.value)
    
    # 4. Push tags to WiseTime
    sync_tags_to_wisetime(matter_id)
```

### 3. WiseTime Integration Points

**What WiseTime Does:**
- Monitors all computer activity (documents, emails, browser)
- Matches activity to tags
- Creates time entries with AI-generated descriptions
- User reviews and approves at end of day
- Posts approved entries to Clio

**What We Build:**
- Auto-populate tags (WiseTime requires manual tag entry otherwise)
- Standardized tag naming convention
- Tag sync from Airtable → WiseTime

### 4. Calendar Time Tracking (NEW)

**Problem:** WiseTime can't track meetings/calls (nothing on computer)

**Solution Options:**

**Option A: Calendar Tag Matching**
```
Calendar Event: "590 Holdings - Immigration Discussion"
                 ↓
WiseTime sees "590 Holdings" tag
                 ↓
Auto-creates time entry for event duration
```

**Option B: Teams Integration**
```
Teams Call → Recording → Transcription → AI Analysis → Tag Identification → Time Entry
```

**Recommendation:** Start with Option A (calendar naming convention), add Option B later

---

## 📋 PHASE 2: CALENDAR AUTOMATION

### ECF Email Processing Flow

```
┌──────────┐    ┌──────────┐    ┌─────────┐    ┌──────────┐    ┌──────────┐
│  OUTLOOK │───▶│ MAKE.COM │───▶│   AI    │───▶│ DEADLINE │───▶│ OUTLOOK  │
│  (ECF    │    │ (Read    │    │(Parse   │    │  RULES   │    │ CALENDAR │
│  Email)  │    │  Email)  │    │ Filing) │    │  ENGINE  │    │          │
└──────────┘    └──────────┘    └─────────┘    └──────────┘    └──────────┘
                                     │
                                     ▼
                              ┌──────────┐
                              │ DOWNLOAD │
                              │ DOCUMENT │
                              │ (if needed)│
                              └──────────┘
```

### Deadline Rules Database

**CRITICAL: Filing date is in the DOCUMENT, not the email timestamp!**

```javascript
// Example deadline rules structure
const deadlineRules = {
  "complaint_served": {
    primary: { days: 33, name: "Answer Due" },
    secondary: [
      { days: 45, name: "Default Deadline" },
      { days: 46, name: "File Default Motion" }
    ],
    reminders: [
      { daysBefore: 7, name: "Answer Due in 1 Week" }
    ]
  },
  "motion_standard": {
    primary: { days: 14, name: "Response Due" },
    reminders: [
      { daysBefore: 3, name: "Motion Response Due Soon" }
    ]
  },
  "motion_complex": {
    primary: { days: 30, name: "Response Due" },
    reminders: [
      { daysBefore: 7, name: "Motion Response Due in 1 Week" }
    ]
  }
};
```

### Cascade Logic

```javascript
// When a primary date changes, update all dependent dates
function cascadeDateChange(eventId, newDate, daysDelta) {
  // Get all events linked to this primary event
  const dependentEvents = getDependentEvents(eventId);
  
  for (const event of dependentEvents) {
    const newEventDate = addDays(event.date, daysDelta);
    updateCalendarEvent(event.id, newEventDate);
  }
}
```

### Calendar Event Naming Convention

**Standardized Format:**
```
{MatterID} - {EventType} - {Description}

Examples:
590 - ANSWER DUE - Brooks v. ABC Corp
590 - HEARING - Motion to Compel
590 - REMINDER - Answer due in 7 days
```

---

## 📋 PHASE 3: AI DOCUMENT INTEGRATION

### My AI Drive Integration

**Client's Choice:** My AI Drive (not ClauseHound initially)

**Key Features:**
- Custom AI agents
- Multiple model access (Claude, Gemini, OpenAI, Groq)
- Email triggers
- Document analysis

**Integration Challenge:**
- Documents live in Clio
- My AI Drive needs its own document copies
- Must keep in sync

**Solution:**
```
Clio Document Upload → Webhook → Make.com → My AI Drive Upload
```

---

## 🔑 API KEYS & ACCOUNTS NEEDED (UPDATED)

### From Client:
| Account | Status | Notes |
|---------|--------|-------|
| **Clio Admin** | ⏳ Pending | Bryan creating |
| **WiseTime Admin** | ⏳ Pending | Bryan creating |
| **Make.com** | ⏳ Pending | Bryan needs to create |
| **My AI Drive** | ⏳ Pending | Bryan sharing access |
| **Microsoft 365** | Existing | For Outlook/Calendar API |

### MKD to Set Up:
| Account | Purpose |
|---------|---------|
| **Airtable** | Tag storage database |
| **OpenAI/Claude API** | Document analysis |
| **Vercel** (backup) | Serverless functions if Make.com insufficient |

---

## ⚠️ CRITICAL CLARIFICATIONS FROM CALL

### 1. Deadline Dates
**WRONG:** Calculate from email received date
**RIGHT:** Calculate from FILING DATE inside the document

Example from call:
> *"Even though this email came in yesterday the 15th, the actual document was filed on the 14th. So the other side would have 33 days from the 14th."*

### 2. Tag Scope
**Previous Understanding:** Just case name and client name
**Actual Need:** Multiple tags per case including:
- All party names
- Case numbers
- Opposing counsel
- Matter type keywords

### 3. WiseTime Current State
**Previous Understanding:** Being used by firm
**Actual State:** Only Bryan has used it, no one else on team yet

### 4. Non-Billable Tracking
**New Requirement:** Track social media/YouTube usage for management oversight (not for billing)

### 5. Calendar Time
**New Requirement:** Calendar events should create time entries (meetings, court appearances)

---

## 📅 IMMEDIATE PRIORITIES

### For Wednesday Meeting (Jan 21):

1. **Research Complete:**
   - [ ] Clio API - webhook capabilities, document access
   - [ ] WiseTime API - programmatic tag creation
   - [ ] Make.com - Clio & WiseTime modules available?

2. **Scope Document:**
   - [ ] Detailed Make.com workflow diagram
   - [ ] Airtable schema for tags
   - [ ] AI prompt for entity extraction
   - [ ] Tag naming convention spec

3. **Questions to Answer:**
   - [ ] Can Make.com create WiseTime tags directly?
   - [ ] What triggers are available from Clio?
   - [ ] How to handle bulk tag creation for existing 100+ cases?

---

## 🧪 TESTING REQUIREMENTS

Bryan offered to:
- Set up tags for a basic case manually
- Let WiseTime track him for a few days
- Show results as baseline

**We Need:**
- Sample documents (non-confidential)
- Test Clio account with realistic data
- Test WiseTime account

---

*Document Updated: January 20, 2026*
*Next Meeting: January 21, 2026 at 11:00 AM ET*
