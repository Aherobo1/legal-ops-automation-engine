# ✅ AI ENGINEER SETUP CHECKLIST
## Things You Need To Do / Set Up For This Project

---

## 🔴 IMMEDIATE SETUP (Before Development Starts)

### Accounts & Access to Create/Obtain

- [ ] **Make.com Account** (Pro or Team plan)
  - URL: https://make.com
  - Need: Paid plan for complex scenarios
  - Why: Core automation platform connecting all systems

- [ ] **OpenAI API Account** OR **Anthropic Claude API**
  - OpenAI: https://platform.openai.com
  - Anthropic: https://console.anthropic.com
  - Need: API key with billing enabled
  - Why: Email parsing, document analysis, AI processing

- [ ] **Microsoft Azure Account** (for Graph API)
  - URL: https://portal.azure.com
  - Need: Azure AD app registration for Outlook access
  - Why: Read court emails from Outlook

- [ ] **Clio Developer Account**
  - URL: https://app.clio.com/api/v4/documentation
  - Need: API credentials (client will provide or you register)
  - Why: Case management integration

- [ ] **WiseTime Account/API Access**
  - URL: https://wisetime.com
  - Need: Admin access or API credentials
  - Why: Time tracking integration

### From Client (Request These)

- [ ] **Remote desktop access** to office computer
- [ ] **Test Outlook email account** credentials
- [ ] **Clio admin credentials** or developer account creation
- [ ] **Sample ECF court notification emails** (5-10 examples)
- [ ] **Document templates** they currently use (10 standard docs mentioned)
- [ ] **Case file samples** for keyword extraction testing
- [ ] **Intake qualification criteria** (what makes a "whale" client?)
- [ ] **List of all current cases** with identifiers for WiseTime setup

---

## 🟡 TOOLS TO INSTALL / SET UP

### Development Environment

- [ ] **VS Code** or preferred IDE
- [ ] **Postman** or **Insomnia** - API testing
- [ ] **Python 3.10+** (for custom scripts if Make.com insufficient)
- [ ] **Node.js** (if building custom integrations)

### Python Libraries (if doing custom development)

```bash
pip install openai anthropic python-dotenv requests pandas
pip install azure-identity msgraph-sdk  # For Microsoft Graph
pip install PyPDF2 pdfplumber  # For PDF parsing
pip install aiohttp asyncio  # For async operations
```

### Make.com Apps to Connect

- [ ] Microsoft Outlook (via Microsoft 365)
- [ ] Clio
- [ ] WiseTime
- [ ] OpenAI / Claude
- [ ] HTTP/Webhooks (for custom endpoints)
- [ ] Google Calendar / Outlook Calendar

---

## 🟢 KNOWLEDGE TO ACQUIRE

### Documentation to Read

- [ ] **Clio API Documentation**
  - https://app.clio.com/api/v4/documentation
  
- [ ] **WiseTime Integration Docs**
  - https://wisetime.com/integrations/
  
- [ ] **Microsoft Graph API** (Mail & Calendar)
  - https://learn.microsoft.com/en-us/graph/api/overview
  
- [ ] **Make.com Documentation**
  - https://www.make.com/en/help
  
- [ ] **ClauseHound** (after demo call)
  - Wait for vendor introduction

### Legal Domain Knowledge

- [ ] Understand **ECF (Electronic Court Filing)** email format
- [ ] Learn **civil litigation timelines**:
  - Complaint → Answer (14 or 30 days depending on motion type)
  - Default check dates
  - Discovery deadlines
  - Motion response windows
- [ ] Understand **Clio Grow** intake form capabilities

---

## 🔧 ARCHITECTURE TO DESIGN

### Phase 1: Revenue Guardian

```
WiseTime ← → Make.com ← → Clio
              ↑
              AI (keyword extraction from case files)
```

**Design Needed:**
- [ ] Case keyword extraction workflow
- [ ] Auto-tagging logic for 100+ cases
- [ ] Error handling for sync failures

### Phase 2: Strategic Docket

```
Outlook Email → Make.com → AI Parser → Calendar Rules Engine → Clio/Outlook Calendar
                              ↓
                    [Document Download if needed]
```

**Design Needed:**
- [ ] Email trigger detection patterns
- [ ] Deadline calculation rules engine
- [ ] Cascade logic for dependent dates
- [ ] Document download & parsing flow (may need custom server)

### Phase 3: Growth Gatekeeper

```
Clio Grow Form → Make.com → AI Analyzer → Routing Logic → Partner Notification
                              ↓
                    Document Upload Analysis
```

**Design Needed:**
- [ ] Dynamic form branching logic
- [ ] Document analysis prompts
- [ ] Qualification scoring system
- [ ] AI transparency messaging

---

## 💾 ENVIRONMENT VARIABLES TO SET UP

Create a `.env` file for your development:

```env
# OpenAI
OPENAI_API_KEY=sk-...

# OR Anthropic
ANTHROPIC_API_KEY=sk-ant-...

# Microsoft Graph
AZURE_TENANT_ID=
AZURE_CLIENT_ID=
AZURE_CLIENT_SECRET=

# Clio
CLIO_CLIENT_ID=
CLIO_CLIENT_SECRET=
CLIO_ACCESS_TOKEN=

# WiseTime
WISETIME_API_KEY=

# Make.com (if using webhooks)
MAKE_WEBHOOK_SECRET=
```

---

## 📋 PRE-MEETING PREP CHECKLIST

For your 2 PM meeting today:

- [x] Read all PDFs ✅
- [x] Understand project scope ✅
- [x] Know the 4 main features ✅
- [x] Understand your role as AI Engineer ✅
- [x] Know what APIs you'll need ✅
- [ ] Prepare discovery questions (see Questions document)
- [ ] Have note-taking ready

---

## 🚀 QUICK START ORDER

When project kicks off, do things in this order:

1. **Get all client access credentials**
2. **Set up Make.com and connect all apps**
3. **Test Clio API connectivity**
4. **Test Outlook/Microsoft Graph connectivity**
5. **Test WiseTime API connectivity**
6. **Build first automation (WiseTime → Clio sync)**
7. **Iterate with client feedback**

---

## 📁 PROJECT FOLDER STRUCTURE (Suggested)

```
/GuilmetteHenderson/
├── /docs/
│   ├── client-requirements.md
│   ├── api-documentation/
│   └── meeting-notes/
├── /make-scenarios/
│   ├── revenue-guardian/
│   ├── strategic-docket/
│   └── growth-gatekeeper/
├── /custom-code/
│   ├── email-parser/
│   ├── document-analyzer/
│   └── utils/
├── /templates/
│   └── [client document templates]
├── /test-data/
│   └── sample-emails/
├── .env
└── README.md
```

---

*Checklist Created: January 16, 2026*
*For: AI Engineer Setup*
