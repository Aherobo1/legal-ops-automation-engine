# 📋 PROJECT SUMMARY & AI ENGINEER REQUIREMENTS
## Bryan Henderson / Guilmette Henderson Law Firm Project
### "Titan Legal Command Center"

---

## 🎯 PROJECT OVERVIEW

### Project Name
**Titan Legal Command Center**

### Client
- **Firm:** Guilmette Henderson (Civil Litigation)
- **Partners:** Bryan Henderson & Tim Guilmette
- **Size:** 12 attorneys + staff
- **Location:** Atlanta, GA
- **Specialties:** Racketeering cases (Bryan), Complex real estate litigation (Tim)

### Project Objective
Build an integrated automation ecosystem that:
1. Recovers lost billable hours through automated time tracking
2. Eliminates human error in deadline management
3. Filters low-quality leads automatically
4. Provides hallucination-free AI document drafting

---

## 🛠️ TECHNICAL STACK & INTEGRATIONS

### Existing Client Systems
| System | Purpose | Integration Required |
|--------|---------|---------------------|
| **Clio** | Case management, billing, document storage | ✅ Core system |
| **Clio Grow** | Client intake forms | ✅ Dynamic form enhancement |
| **WiseTime** | Time tracking | ✅ Clio integration |
| **Microsoft Outlook** | Email | ✅ Email parsing |
| **Claude (Team)** | AI assistant | ⚠️ May be replaced |
| **Lexis AI+** | Legal research | 📌 Existing, no changes |
| **Notion** | Project management | 📌 May be optimized/replaced |

### New Systems to Integrate
| System | Purpose | Notes |
|--------|---------|-------|
| **ClauseHound** | Legal AI drafting, knowledge base | SOC2 compliant, no hallucinations |
| **Make.com** | Automation/integration middleware | Connects all systems |
| **Custom Server** | If Make.com can't handle complex logic | For email parsing/downloads |

---

## 👨‍💻 AI ENGINEER REQUIREMENTS

### Your Role
As the AI Engineer, you are responsible for:
1. **AI Integration** - Connecting AI services to the automation workflows
2. **Email Parsing AI** - Building the system that reads court emails and extracts deadlines
3. **Document Analysis AI** - Intake form document triage (whale vs. refer out)
4. **ClauseHound Integration** - Working with their team on the "Firm Brain" setup
5. **Prompt Engineering** - Configuring AI to follow firm templates and rules

---

## 🔑 API KEYS & SERVICES YOU'LL NEED

### Confirmed/Likely Required

| Service | Purpose | API/Access Needed | Priority |
|---------|---------|-------------------|----------|
| **Make.com** | Automation platform | Make.com account + API access | 🔴 HIGH |
| **OpenAI API** OR **Anthropic Claude API** | AI processing for email parsing, document analysis | API Key | 🔴 HIGH |
| **Microsoft Graph API** | Outlook email access | Azure AD app registration, OAuth tokens | 🔴 HIGH |
| **Clio API** | Case management integration | Clio Developer API credentials | 🔴 HIGH |
| **WiseTime API** | Time tracking integration | WiseTime API access | 🔴 HIGH |
| **ClauseHound** | Legal AI drafting | Partner access (coordinated through Edwin) | 🟡 MEDIUM |

### Potential Additional Services

| Service | Purpose | When Needed |
|---------|---------|-------------|
| **Custom Server/VPS** | If Make.com can't handle document downloads from ECF emails | If native integration fails |
| **Document Parsing API** (e.g., Azure Document Intelligence, AWS Textract) | Extract data from uploaded PDFs | For intake document analysis |
| **Calendar API (Outlook/Google)** | Write events to firm calendar | For Strategic Docket phase |
| **Vector Database** (Pinecone, Weaviate, etc.) | If building custom RAG for ClauseHound alternative | If not using ClauseHound |

---

## 📝 DETAILED FEATURE REQUIREMENTS (AI Engineer Focus)

### PHASE 1: Revenue Guardian (AI Time Capture)
**Timeline:** 4 weeks

**Your Tasks:**
1. Set up Make.com scenarios for WiseTime ↔ Clio sync
2. Configure AI tagging rules:
   - Parse case files to extract keywords, client names, case numbers
   - Auto-populate WiseTime tags for ~100+ cases
   - Create pattern system for consistent tagging
3. Handle edge cases where native integration fails

**Technical Notes:**
- WiseTime has native Clio integration - may just need configuration
- If native fails, Make.com bridges the gap
- AI needed to auto-generate case keywords from case files

**Acceptance Criteria:**
- ✅ WiseTime integrates directly with Clio
- ✅ System auto-tags activities based on case keywords and client names
- ✅ Integration handles server rules via Make.com if native integration fails

---

### PHASE 2: Strategic Docket (AI Calendaring)
**Timeline:** 4 weeks

**Your Tasks:**
1. Build AI email parser for court notifications (ECF system)
2. Create rules engine for procedural deadlines:
   - "Complaint filed" → Answer due (14 or 30 days)
   - Default check dates
   - Dependent deadline cascading
3. Handle document downloads from emails when needed
4. Write to firm-wide master calendar

**Technical Notes:**
- Court emails often require downloading attached documents to understand the filing
- Need Microsoft Graph API for Outlook access
- May need custom server if Make.com can't handle document downloads
- Must sync with both Clio and Outlook calendars

**Acceptance Criteria:**
- ✅ AI parser scans Outlook emails for triggers (e.g., "complaint filed")
- ✅ System calculates dependent dates (14/30 days) automatically
- ✅ Updates firm-wide calendar
- ✅ If a date moves, prompts cascade adjustments to all dependent deadlines

---

### PHASE 3: Growth Gatekeeper (AI Intake)
**Timeline:** 4 weeks

**Your Tasks:**
1. Build dynamic intake form logic in Clio Grow (via Make.com)
2. Create AI document analyzer:
   - Analyzes uploaded documents from potential clients
   - Flags "whale" clients vs. referrals
   - Applies qualification criteria ($25k+ threshold, urgency, etc.)
3. Route qualified leads to appropriate partner
4. Ensure AI is clearly labeled to users

**Technical Notes:**
- Forms must adapt based on case type selection
- Document analysis needs to extract: value, deadlines, parties
- Client must know they're interacting with AI assistant

**Acceptance Criteria:**
- ✅ Clio Grow forms update dynamically based on user input
- ✅ AI analyzes uploaded documents to flag high-priority vs. refer-out
- ✅ System clarifies to user they're interacting with AI assistant

---

### PHASE 4: ClauseHound Integration (AI Drafting)
**Timeline:** Separate track (demo call first)

**Your Tasks:**
1. Attend demo call with ClauseHound team
2. Understand integration requirements
3. Help build "Firm Brain" knowledge base:
   - Upload existing templates and successful documents
   - Set up searchable, filterable library
   - Configure playbooks and checklists
4. Ensure verifiable output (source citations)

**Technical Notes:**
- ClauseHound is SOC2 compliant
- Built specifically for legal use - no hallucinations
- Output must be verifiable against source text
- May need to help create template rules for ~10 standardized document types

**Acceptance Criteria:**
- ✅ Creation of searchable, filterable "Firm Brain" library
- ✅ Output verifiable against source text
- ✅ Allows creation of reusable templates/playbooks
- ✅ ZERO hallucinations

---

## 🔒 SECURITY & COMPLIANCE REQUIREMENTS

| Requirement | Details |
|-------------|---------|
| **SOC2 Compliance** | All AI tools must be SOC2 compliant |
| **Zero Hallucination Policy** | AI must NEVER fabricate citations or facts |
| **Data Privacy** | Strict adherence to legal data privacy standards |
| **Transparent AI** | External clients must know when interacting with AI |
| **No Training on Data** | Ensure AI providers don't use firm data for training |

---

## 🖥️ ACCESS REQUIREMENTS

| Access Needed | Purpose | How to Get |
|---------------|---------|------------|
| **Remote desktop access** | Configure WiseTime, review documents | Client to provide credentials |
| **Clio admin access** | API setup, form configuration | Client to provide or create dev account |
| **Test email account** | Test email parsing | Client to provide |
| **Sample court emails** | Build and test parser | Client to provide examples |
| **Document templates** | Build playbooks | Client to share existing templates |
| **Qualification criteria** | Configure intake AI | Discovery session with partners |

---

## 📊 SUCCESS METRICS

| Metric | Target |
|--------|--------|
| Billable time recapture | Recover estimated 20% lost hours |
| Document drafting time | 50% reduction |
| Calendar accuracy | 100% accuracy in automated court deadlines |
| Lead filtering | Automatic filtering before reaching attorney desk |
| Real-time sync | Automations trigger substantially in real-time |

---

## 📅 PROJECT TIMELINE OVERVIEW

| Phase | Duration | Start | Focus |
|-------|----------|-------|-------|
| **Architecture & Planning** | 2-4 weeks | Kickoff | Blueprint everything |
| **Phase 1: Revenue Guardian** | 4 weeks | After planning | WiseTime + Clio |
| **Phase 2: Strategic Docket** | 4 weeks | After Phase 1 | Email parsing + Calendar |
| **Phase 3: Growth Gatekeeper** | 4 weeks | After Phase 2 | Intake automation |
| **ClauseHound Integration** | TBD | Parallel track | Firm Brain setup |

---

## 📞 KEY CONTACTS

| Person | Role | Notes |
|--------|------|-------|
| **Bryan Henderson** | Partner, main contact | Tech-savvy partner, ADHD - will need reminders |
| **Tim Guilmette** | Partner | Less tech-savvy |
| **Edwin Chung** | MKD Project Lead | First point of contact |
| **Ryan** | MKD Tech Lead | Oversees architecture |
| **ClauseHound Rep** | External partner | Demo call to be scheduled |

---

## ⚠️ IMPORTANT NOTES FOR AI ENGINEER

1. **Client is "not tech-savvy"** - System must be plug-and-play
2. **Bryan is ADHD/autistic** - Expects reminders, late-night emails are normal
3. **High-stakes environment** - Errors could mean malpractice, sanctions, news stories
4. **Ongoing relationship** - This is Phase 1 of a long-term partnership
5. **Availability** - Client says they'll be "super available" - use that advantage
6. **Remote access** - Will need to configure on their actual office computers

---

*Document Created: January 16, 2026*
*For: AI Engineer - Discovery Meeting Prep*
*Meeting Time: 2:00 PM Today*
