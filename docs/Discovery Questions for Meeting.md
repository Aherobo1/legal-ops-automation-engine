# ❓ DISCOVERY QUESTIONS FOR 2PM MEETING
## Questions to Ask / Clarify Before Development

---

## 🔴 HIGH PRIORITY QUESTIONS (Must Ask)

### API & Access

1. **Clio API Access:**
   - Do you have Clio developer API credentials already, or do we need to register?
   - What Clio plan are you on? (affects API rate limits)
   - Who has admin access to Clio?

2. **WiseTime Status:**
   - Is WiseTime currently installed on all attorney computers?
   - Do you have the previous WiseTime configuration/tags from Bryan's old firm setup?
   - What's your WiseTime subscription level?

3. **Microsoft/Outlook:**
   - Is this Microsoft 365 Business or Enterprise?
   - Do you have an IT admin who can approve Azure AD app registration?
   - Are there any email security policies that might block API access?

4. **Remote Access:**
   - What remote desktop solution do you prefer? (TeamViewer, AnyDesk, RDP?)
   - Which specific computer should we configure?
   - Business hours for remote access - what time zone? (Atlanta = EST)

---

### Email Parsing (Strategic Docket)

5. **ECF Email Format:**
   - Can you forward me 5-10 sample ECF court notification emails?
   - Are all courts you work with using ECF, or are there different systems?
   - Do some court emails require you to download a document to see the actual filing?

6. **Deadline Rules:**
   - Can you provide a complete list of deadline rules? For example:
     - Complaint filed → Answer due in X days
     - Motion for Summary Judgment → Response in X days
     - What other triggers and corresponding deadlines exist?
   - Do deadline rules vary by court/jurisdiction?
   - Who currently knows all these rules? (Need to document them)

7. **Calendar:**
   - Is there one master firm calendar, or individual attorney calendars?
   - What calendar system? (Outlook, Clio calendar, both?)
   - Who should receive calendar notifications?

---

### Intake (Growth Gatekeeper)

8. **Qualification Criteria:**
   - What specifically makes a case a "whale"? 
     - Minimum value threshold? ($25k mentioned - is that accurate?)
     - Case types you definitely want?
     - Case types to always refer out?
   - What questions determine if a lead is qualified?

9. **Document Analysis:**
   - What documents do potential clients typically upload?
   - What should AI look for in those documents to determine case quality?
   - What information must be extracted?

10. **AI Transparency:**
    - Exact wording you want when notifying users they're interacting with AI?
    - At what point should human takeover happen?

---

### AI Drafting (ClauseHound / Firm Brain)

11. **Document Templates:**
    - What are the 10 standardized documents Bryan mentioned?
    - Do you have templates for each already?
    - Are templates in Word format? PDF?

12. **ClauseHound Demo:**
    - When is the demo call scheduled?
    - Will both partners attend?

13. **Existing Documents:**
    - How many existing documents should go into the "Firm Brain"?
    - How are they currently organized?
    - Any documents that should NOT be included? (confidentiality concerns)

---

## 🟡 MEDIUM PRIORITY QUESTIONS

### WiseTime Setup

14. **Case Keywords:**
    - For the ~100 existing cases, is there a master list with:
      - Case names
      - Case numbers
      - Client names
      - Key parties/defendants
      - Unique identifiers
    - Where is this information stored? (Clio? Spreadsheet?)

15. **Tagging Patterns:**
    - Did Bryan document any tagging patterns from his previous WiseTime setup?
    - What categories of time entries exist? (Research, Drafting, Calls, etc.)

### Workflow & Processes

16. **Current Workflow Documentation:**
    - Is there any existing documentation of current workflows?
    - Can we shadow/interview an attorney to understand daily workflow?

17. **Notion:**
    - Are you keeping Notion, or should we look at alternatives?
    - What's in Notion now that we need to preserve/migrate?

18. **Error Handling:**
    - What should happen if automation fails? (Who gets notified?)
    - Is there an IT person or office manager who handles tech issues?

---

## 🟢 LOWER PRIORITY / NICE TO CLARIFY

### Security & Compliance

19. **Data Handling:**
    - Any specific data privacy requirements beyond standard SOC2?
    - Do you have a data processing agreement template we should sign?
    - Any bar association requirements for AI usage we should know about?

20. **Client Communication:**
    - For the AI intake, can the AI make promises/commitments, or only gather info?
    - What's your policy on AI-generated content going to clients?

### Team & Training

21. **Training:**
    - Who will be the "power users" we train on each system?
    - What's the tech comfort level of the team overall?
    - Preferred training format? (Live sessions, video tutorials, documentation?)

22. **Rollout:**
    - Do you want to pilot with a few cases first, or firm-wide launch?
    - Any attorneys resistant to change we should be aware of?

### Future Considerations

23. **Phase 2 Features:**
    - The proposal mentioned "Phase 2 Feature Enhancements" - what's on that list?
    - Any other pain points not covered in current scope?

24. **Growth Plans:**
    - You mentioned "quickly growing" - what's the growth trajectory?
    - Will we need to scale these systems? How many attorneys in 2 years?

---

## 🤔 THINGS THAT AREN'T CLEAR FROM THE DOCS

1. **Make.com vs Custom Code:**
   - Ryan mentioned "if Make.com can't handle it, we'll write custom code"
   - Who decides when to switch? What's the trigger?
   - If custom server needed - who hosts it? Client or MKD?

2. **ClauseHound Pricing:**
   - Is ClauseHound a separate cost to the client?
   - What's the licensing model?
   - Is MKD a reseller/partner or just recommending?

3. **Document Download from ECF:**
   - Bryan mentioned sometimes you "have to download the document and read through it"
   - How do we authenticate to download from ECF?
   - Is there an ECF API, or is it always manual download?

4. **Specific Court Rules:**
   - Do deadline rules vary by:
     - Federal vs State court?
     - Different districts?
     - Judge-specific preferences?

5. **Existing Data Migration:**
   - Are there existing time entries that need migration?
   - Historical documents to upload to Firm Brain?
   - How far back do we go?

6. **Integration Order:**
   - The phases are sequential in the timeline, but can we work on them in parallel?
   - Does Phase 1 need to be 100% complete before Phase 2 starts?

7. **Testing Environment:**
   - Is there a Clio sandbox/test environment?
   - Can we create test cases that won't affect real client data?

---

## 📝 NOTES SECTION
*(Use this during the meeting)*

---

---

---

---

---

*Questions Prepared: January 16, 2026*
*For: 2:00 PM Discovery Meeting*
