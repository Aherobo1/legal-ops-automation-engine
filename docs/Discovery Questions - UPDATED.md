# ❓ UPDATED DISCOVERY QUESTIONS
## Post-Call Questions & Research Items - January 20, 2026

---

## ✅ QUESTIONS ANSWERED IN DISCOVERY CALL

| Question | Answer |
|----------|--------|
| What's the WiseTime setup status? | Only Bryan uses it, no tags set up, needs full configuration |
| How are deadlines calculated? | From FILING DATE in document, NOT email timestamp |
| What's the answer deadline? | 33 days (not 30 as previously thought) |
| Who coordinates scheduling? | Courtney Cox - Bryan's assistant |
| What AI platform? | My AI Drive (has multiple models: Claude, Gemini, OpenAI, Groq) |
| Backend approach? | NO server - use Make.com + Airtable + Vercel (if needed) |
| How many cases? | ~100+ across firm (Bryan mentioned 150 at one point) |
| Document storage? | Clio → Documents → Pleadings folder for court filings |

---

## 🔴 QUESTIONS STILL NEED ANSWERS (For Wednesday Meeting)

### Technical Research Needed:

1. **Clio API Capabilities:**
   - Does Clio have webhooks for document uploads?
   - Can we programmatically access document contents?
   - What authentication method? (OAuth? API Key?)

2. **WiseTime API:**
   - Can we create tags programmatically via API?
   - Is there a bulk tag creation endpoint?
   - How does WiseTime-Clio native integration work exactly?

3. **Make.com Modules:**
   - Is there a native Clio module in Make.com?
   - Is there a native WiseTime module in Make.com?
   - If not, can we use HTTP/Webhook modules?

4. **My AI Drive:**
   - What's the API for uploading documents?
   - Can it integrate with Make.com?
   - How do email triggers work?

### From Client (Still Needed):

5. **Full Deadline Rules:**
   - Complete list of all filing types and their deadline rules
   - What are ALL the dependent deadlines from each filing type?
   - Any jurisdiction-specific rules (Federal vs State)?

6. **Tag Naming Convention:**
   - What standard format for calendar events?
   - Bryan mentioned "Tyrone Pool 00001" format - is this the standard?

7. **Existing Cases:**
   - How to handle the existing 100+ cases that need tags?
   - One-time bulk import or gradual rollout?

8. **Non-Billable Tracking:**
   - What categories to track (social media, YouTube, etc.)?
   - Who sees this data? Just partners?
   - Any privacy considerations with staff?

---

## 🟡 ARCHITECTURE QUESTIONS (Internal Discussion)

### Make.com Flow Questions:

1. **Trigger Mechanism:**
   - When a document is uploaded to Clio, what triggers Make.com?
   - Polling? Webhook? Scheduled check?

2. **Tag Storage:**
   - Why Airtable vs other options?
   - How does WiseTime read from Airtable?
   - Or do we push from Airtable → WiseTime?

3. **AI Processing:**
   - Which AI model for document entity extraction?
   - Make.com has OpenAI module - does it have Claude?
   - Token limits for large legal documents?

4. **Failure Handling:**
   - What if document parsing fails?
   - What if WiseTime API is down?
   - How to handle retries?

### Calendar System Questions:

5. **Calendar Integration:**
   - Microsoft Graph API for Outlook Calendar?
   - How to link calendar events as "dependent" on each other?
   - Database needed for dependency tracking?

6. **Cascade Logic:**
   - Where does the cascade logic run? Make.com? Custom code?
   - How to identify which events depend on which?
   - What if cascade creates conflicts?

---

## 🟢 QUESTIONS FOR FUTURE PHASES

### Phase 2 (Calendar):

1. How to handle manual reschedules by agreement between parties?
2. What email format does ECF use? Is it consistent?
3. How to authenticate to download documents from ECF links?

### Phase 3 (AI Drafting):

1. What are the 10 standardized documents Bryan mentioned?
2. How to keep Clio ↔ My AI Drive document sync?
3. What's the structure of custom agents in My AI Drive?

---

## 📋 RESEARCH TASKS FOR TEAM

| Task | Assigned To | Deadline |
|------|-------------|----------|
| Research Clio API docs | Victor | Jan 21 |
| Research WiseTime API docs | Victor | Jan 21 |
| Research Make.com Clio module | Roman | Jan 21 |
| Test Make.com + Airtable integration | Roman | Jan 21 |
| Document AI entity extraction prompts | AI Engineer | Jan 21 |
| Create Airtable schema proposal | Roman | Jan 21 |

---

## 📝 NOTES FROM CALL TO INVESTIGATE

1. **"Shine case is colloquially named but it's Tyrone Pool 00001 in the system"**
   - Naming inconsistency is a problem
   - Tags need to handle both colloquial and official names

2. **"We bill in 2/10 of an hour increments"**
   - 12 minutes = 0.2 hours minimum billing
   - WiseTime needs to round appropriately

3. **"Ryan said: if Make.com is not good enough, use Vercel"**
   - Need to identify Make.com limitations early
   - Have Vercel functions ready as backup

4. **"Calendar events named with case ID would trigger time capture"**
   - This is a workaround, not native functionality
   - Naming convention is CRITICAL

---

*Updated: January 20, 2026*
*Next Meeting: January 21, 2026 at 11:00 AM ET*
