# 🔄 PHASE 1 ARCHITECTURE - DETAILED EXPLANATION
## Understanding Each Component & The Webhook/Trigger System

---

## 📊 THE COMPLETE FLOW (What the Diagram Shows)

```
STEP 1: CLIO (Trigger)
    ↓ Webhook/Trigger
STEP 2: MAKE.COM (Automation Hub)
    ↓
STEP 3: OPENAI/CLAUDE (AI Analysis)
    ↓
STEP 4: AIRTABLE (Tag Storage)
    ↓
STEP 5: WISETIME (Time Tracking)
    ↓
STEP 6: CLIO (Billing - Back to Start)
```

---

## 🎯 STEP 1: CLIO - THE TRIGGER SOURCE

### What is Clio?
Clio is the law firm's **case management software**. It stores:
- All their cases (called "Matters")
- Client information
- Documents (complaints, motions, contracts)
- Contacts (opposing counsel, witnesses, etc.)
- Time entries and billing

### What Events Trigger Our System?

| Event | What Happens | Example |
|-------|--------------|---------|
| **New Matter** | Attorney creates a new case | "590 Holdings - Brooks v. ABC Corp" |
| **New Document** | Someone uploads a file to a case | Complaint.pdf uploaded to 590 Holdings |
| **New Contact** | New person added to a case | Opposing counsel "Sarah Johnson" added |

### Why These Triggers Matter:
Each of these events means **new information** that WiseTime needs to know about. If WiseTime doesn't have tags for "Sarah Johnson", it won't recognize when an attorney is emailing her and won't track that time.

---

## ⚡ THE WEBHOOK/TRIGGER - THE MOST IMPORTANT PART

### What is a Webhook?

Think of a webhook as a **doorbell**. 

**Without a webhook (Polling):**
- You sit by the window watching for the mailman
- Every 5 minutes you check: "Is there mail? Is there mail? Is there mail?"
- Wastes your time and energy

**With a webhook:**
- The mailman rings your doorbell when mail arrives
- You only get up when there's actually something to do
- Efficient!

### How Does It Work Technically?

```
┌─────────────────────────────────────────────────────────────────┐
│                    WEBHOOK FLOW                                  │
└─────────────────────────────────────────────────────────────────┘

1. We give Clio a URL (the "doorbell address"):
   https://hook.make.com/abc123xyz

2. We tell Clio: "Whenever something happens, send a message to this URL"

3. Attorney creates new matter "590 Holdings"

4. Clio automatically sends HTTP POST request to our URL:
   
   POST https://hook.make.com/abc123xyz
   {
     "event": "matter.created",
     "data": {
       "id": "12345",
       "display_number": "590",
       "description": "590 Holdings",
       "client": {
         "name": "Jason Brooks"
       },
       "practice_area": "Foreclosure"
     }
   }

5. Make.com receives this, wakes up, and starts the automation
```

### Types of Triggers:

| Trigger Type | How It Works | When to Use |
|--------------|--------------|-------------|
| **Webhook (Instant)** | Clio notifies Make.com immediately | Best option - real-time |
| **Polling (Scheduled)** | Make.com checks Clio every X minutes | Backup if webhook unavailable |
| **Manual** | Someone clicks "Run" button | Testing only |

### Setting Up the Webhook in Make.com:

**Step 1:** In Make.com, create a new Scenario

**Step 2:** Add a "Webhooks" module as the first step
- Choose "Custom Webhook"
- Make.com generates a URL like: `https://hook.make.com/abc123xyz`

**Step 3:** Copy that URL

**Step 4:** In Clio's settings, find "Webhooks" or "API Settings"
- Add new webhook
- Paste the Make.com URL
- Select events: "Matter Created", "Document Created", "Contact Created"

**Step 5:** Save. Now whenever those events happen, Clio calls Make.com automatically.

### What Data Does the Webhook Send?

When a **new matter** is created:
```json
{
  "event_type": "matter.created",
  "timestamp": "2026-01-20T14:30:00Z",
  "data": {
    "id": "987654",
    "display_number": "590",
    "description": "590 Holdings",
    "status": "Open",
    "client": {
      "id": "111",
      "name": "Jason Brooks",
      "email": "jason@email.com"
    },
    "practice_area": {
      "name": "Foreclosure"
    },
    "responsible_attorney": {
      "name": "Bryan Henderson"
    }
  }
}
```

When a **new document** is uploaded:
```json
{
  "event_type": "document.created",
  "timestamp": "2026-01-20T15:45:00Z",
  "data": {
    "id": "doc_456",
    "name": "First Amended Complaint.pdf",
    "matter": {
      "id": "987654",
      "display_number": "590"
    },
    "document_category": "Pleading",
    "content_type": "application/pdf",
    "download_url": "https://app.clio.com/api/v4/documents/doc_456/download"
  }
}
```

---

## 🤖 STEP 2: MAKE.COM - THE AUTOMATION HUB

### What is Make.com?
Make.com (formerly Integromat) is a **visual automation platform**. It's like a flowchart that actually runs code.

### What Does It Do in Our System?

```
┌─────────────────────────────────────────────────────────────────┐
│                    MAKE.COM'S JOB                                │
└─────────────────────────────────────────────────────────────────┘

1. RECEIVES EVENT
   - Webhook delivers data from Clio
   - Make.com wakes up

2. FETCHES DATA
   - If it's a document, download the file
   - If it's a matter, get full details
   - Makes additional API calls to Clio if needed

3. CALLS AI
   - Sends document text to OpenAI/Claude
   - Gets back extracted entities (names, numbers)

4. TRANSFORMS DATA
   - Takes AI response and formats it
   - Creates tag records for Airtable
   - Formats API calls for WiseTime

5. ORCHESTRATES FLOW
   - Handles errors
   - Retries if something fails
   - Logs what happened
```

### Make.com Visual Example:

```
┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐
│ Webhook  │───▶│  Router  │───▶│  Clio    │───▶│  OpenAI  │───▶│ Airtable │
│ Trigger  │    │ (Branch) │    │ Get Doc  │    │ Analyze  │    │  Create  │
└──────────┘    └──────────┘    └──────────┘    └──────────┘    └──────────┘
                    │                                                │
                    │ If new matter only                             │
                    ▼                                                ▼
               ┌──────────┐                                    ┌──────────┐
               │ Airtable │                                    │ WiseTime │
               │  Create  │                                    │  Sync    │
               └──────────┘                                    └──────────┘
```

---

## 🧠 STEP 3: OPENAI/CLAUDE - AI ANALYSIS

### What Does the AI Do?

The AI reads legal documents and extracts important information automatically.

### The Problem It Solves:

**Without AI:**
- Human reads 50-page complaint
- Manually writes down all party names
- Manually finds case number
- Manually identifies opposing counsel
- Takes 30+ minutes per document

**With AI:**
- AI reads entire document in seconds
- Extracts all entities automatically
- Returns structured data
- Takes 5-10 seconds

### How We Use It:

**Input:** Raw document text
```
UNITED STATES DISTRICT COURT
NORTHERN DISTRICT OF GEORGIA

Case No. 2024-CV-98765

JASON BROOKS and BROOKS FAMILY TRUST,
    Plaintiffs,
v.
ABC CORPORATION and JOHN SMITH,
    Defendants.

FIRST AMENDED COMPLAINT

Plaintiffs Jason Brooks and Brooks Family Trust, by and through 
their attorneys, Henderson & Guilmette LLP, file this First Amended 
Complaint against Defendants ABC Corporation and John Smith...

Respectfully submitted,

/s/ Bryan Henderson
Bryan Henderson, Esq.
Henderson & Guilmette LLP
Attorney for Plaintiffs

CERTIFICATE OF SERVICE
I certify that a copy was served on:
Sarah Johnson, Esq.
Johnson & Associates
Attorney for Defendants
```

**Our Prompt to AI:**
```
Extract the following from this legal document and return as JSON:
- case_number
- plaintiffs (list)
- defendants (list)  
- opposing_counsel (list)
- judge
- court
- document_type

DOCUMENT:
{document text here}
```

**Output:** Structured JSON
```json
{
  "case_number": "2024-CV-98765",
  "plaintiffs": ["Jason Brooks", "Brooks Family Trust"],
  "defendants": ["ABC Corporation", "John Smith"],
  "opposing_counsel": ["Sarah Johnson, Johnson & Associates"],
  "judge": null,
  "court": "United States District Court, Northern District of Georgia",
  "document_type": "complaint"
}
```

### Why This Matters:

Now we have **clean, structured data** that we can turn into WiseTime tags!

---

## 🗄️ STEP 4: AIRTABLE - TAG DATABASE

### What is Airtable?
Airtable is like Excel/Google Sheets but designed as a database. It's easy to use and has a great API.

### Why Do We Need It?

| Reason | Explanation |
|--------|-------------|
| **Central Storage** | One place to see all tags for all matters |
| **Deduplication** | Check if tag already exists before creating |
| **Audit Trail** | Track when tags were created, by what trigger |
| **Backup** | If WiseTime loses data, we can resync from Airtable |
| **Reporting** | See how many tags per matter, find gaps |

### Our Airtable Structure:

**Table: Matters**
| Matter_ID | Matter_Name | Client_Name | Clio_ID | Created |
|-----------|-------------|-------------|---------|---------|
| 590 | 590 Holdings | Jason Brooks | abc123 | 2026-01-20 |
| 591 | Smith Case | John Smith | def456 | 2026-01-21 |

**Table: Tags**
| Tag_ID | Matter_ID | Tag_Type | Tag_Value | Synced_to_WiseTime |
|--------|-----------|----------|-----------|-------------------|
| 1 | 590 | CLIENT | Jason Brooks | ✓ |
| 2 | 590 | PLAINTIFF | Jason Brooks | ✓ |
| 3 | 590 | PLAINTIFF | Brooks Family Trust | ✓ |
| 4 | 590 | DEFENDANT | ABC Corporation | ✓ |
| 5 | 590 | DEFENDANT | John Smith | ✓ |
| 6 | 590 | OPPOSING_COUNSEL | Sarah Johnson | ✓ |
| 7 | 590 | CASE_NUMBER | 2024-CV-98765 | ✓ |

### The Flow:

```
AI extracts: ["Jason Brooks", "ABC Corporation", "Sarah Johnson"]
                              ↓
Make.com checks Airtable: "Does tag 'Jason Brooks' exist for matter 590?"
                              ↓
              ┌───────────────┴───────────────┐
              ↓                               ↓
         NO: Create it                   YES: Skip it
              ↓                               
    Airtable record created                   
              ↓
    Sync to WiseTime
```

---

## ⏱️ STEP 5: WISETIME - TIME TRACKING

### What is WiseTime?
WiseTime is software that runs on each attorney's computer and:
- Monitors what applications they use
- Tracks how long they spend in each document/email/website
- Matches activity to "tags" (keywords)
- Creates time entries automatically

### How Tags Work in WiseTime:

```
┌─────────────────────────────────────────────────────────────────┐
│                    WISETIME TAG MATCHING                         │
└─────────────────────────────────────────────────────────────────┘

Tags for Matter 590:
- "Jason Brooks"
- "590 Holdings"  
- "ABC Corporation"
- "2024-CV-98765"
- "Sarah Johnson"

Attorney opens email...
┌──────────────────────────────────────────────────────────┐
│ From: sarah.johnson@law.com                              │
│ Subject: RE: Brooks v. ABC - Discovery Response          │
│                                                          │
│ Hi Bryan,                                                │
│ Attached is our response to your discovery requests      │
│ in the Jason Brooks matter...                            │
└──────────────────────────────────────────────────────────┘

WiseTime scans and finds:
✓ "sarah.johnson" → matches "Sarah Johnson" tag
✓ "Jason Brooks" → matches "Jason Brooks" tag
✓ "Brooks" → partial match

WiseTime conclusion: This is Matter 590!
→ Track this time against 590 Holdings
```

### What We Send to WiseTime:

```
POST /api/tags
{
  "name": "Jason Brooks",
  "keywords": ["Jason Brooks", "J. Brooks", "Brooks, Jason"],
  "matter_id": "590",
  "matter_name": "590 Holdings"
}
```

### The User Experience:

At end of day, attorney opens WiseTime and sees:

```
┌─────────────────────────────────────────────────────────────────┐
│ TODAY'S TIME                                      January 20    │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│ 590 Holdings                                           2.4 hrs  │
│ ├── Email correspondence with opposing counsel         0.5 hrs │
│ ├── Document review: First Amended Complaint           1.2 hrs │
│ └── Legal research on foreclosure procedures           0.7 hrs │
│                                                                 │
│ 591 Smith Case                                         1.1 hrs  │
│ └── Drafted motion to compel                           1.1 hrs │
│                                                                 │
│ Untagged                                               0.3 hrs  │
│ └── General email, admin tasks                         0.3 hrs │
│                                                                 │
│                              [Review & Post to Clio] [Dismiss]  │
└─────────────────────────────────────────────────────────────────┘
```

Attorney clicks "Review & Post to Clio" → Time entries sent to billing!

---

## 💰 STEP 6: CLIO (BILLING) - COMPLETING THE LOOP

### What Happens:

WiseTime sends time entries back to Clio:

```
POST /api/time_entries
{
  "matter_id": "590",
  "user_id": "bryan_henderson",
  "date": "2026-01-20",
  "quantity": 0.5,
  "quantity_in_hours": 0.5,
  "note": "Email correspondence with opposing counsel Sarah Johnson regarding discovery response in Brooks v. ABC matter",
  "activity_description": "Email"
}
```

### In Clio, It Appears As:

```
┌─────────────────────────────────────────────────────────────────┐
│ 590 Holdings - Time & Expenses                                  │
├─────────────────────────────────────────────────────────────────┤
│ Date       │ Attorney │ Description                    │ Hours │
├────────────┼──────────┼────────────────────────────────┼───────┤
│ 01/20/2026 │ B.Hend   │ Email correspondence with      │ 0.5   │
│            │          │ opposing counsel Sarah Johnson │       │
│            │          │ re: discovery response         │       │
├────────────┼──────────┼────────────────────────────────┼───────┤
│ 01/20/2026 │ B.Hend   │ Document review: First Amended │ 1.2   │
│            │          │ Complaint                      │       │
├────────────┼──────────┼────────────────────────────────┼───────┤
│ 01/20/2026 │ B.Hend   │ Legal research - foreclosure   │ 0.7   │
│            │          │ procedures                     │       │
└────────────┴──────────┴────────────────────────────────┴───────┘
                                                   TOTAL: 2.4 hrs
```

### The Circle is Complete:

```
CLIO (Matter Created)
    ↓ webhook
MAKE.COM (Process)
    ↓
AI (Extract info)
    ↓
AIRTABLE (Store tags)
    ↓
WISETIME (Track time)
    ↓
CLIO (Bill client) ← BACK TO START!
```

---

## 🔑 KEY CONCEPTS SUMMARY

| Term | What It Means | Analogy |
|------|---------------|---------|
| **Webhook** | Automatic notification when something happens | Doorbell ringing |
| **Trigger** | The event that starts the automation | Someone pressing the doorbell |
| **Make.com** | The automation platform that connects everything | The butler who answers the door |
| **API** | How software talks to other software | The language the butler speaks |
| **Tag** | A keyword WiseTime looks for | A name tag at a party |
| **Entity Extraction** | AI finding important info in documents | Highlighting names in a book |

---

## ❓ COMMON QUESTIONS

**Q: What if Clio doesn't support webhooks?**
A: We use "polling" - Make.com checks Clio every 5-15 minutes for new items. Less efficient but works.

**Q: What if the AI extracts wrong information?**
A: Tags sync to WiseTime but attorneys review time entries before posting. Wrong tags just won't match anything.

**Q: What about existing 100+ cases?**
A: One-time bulk import: Export all matters from Clio, run through our system to create tags.

**Q: How fast is this?**
A: With webhooks: ~10-30 seconds from Clio event to WiseTime tag created.

**Q: What does it cost?**
A: Make.com ~$15/month, OpenAI ~$5-20/month (depends on documents). Airtable is free.

---

*Document Created: January 20, 2026*
*For: Phase 1 Technical Understanding*
