# 📞 DISCOVERY CALL SUMMARY - January 20, 2026
## Kickoff Call with Bryan Henderson & Courtney Cox

---

## 🎯 CALL PARTICIPANTS

| Person | Role |
|--------|------|
| **Bryan Henderson** | Client - Partner at Guilmette Henderson |
| **Courtney Cox** | Client - Bryan's Assistant/Paralegal |
| **Ryan** | MKD - Tech Lead |
| **A. Rana (Amjad)** | MKD - Project Manager |
| **Roman** | MKD - Developer |
| **Victor** | MKD - Developer (joined late) |

---

## 📋 KEY TAKEAWAYS

### Phase 1: Time Tracking (PRIMARY FOCUS)

**The Core Problem:**
- Law firms lose 10-30% of billable time due to poor tracking
- Currently, attorneys manually enter time in Clio
- Bryan is the ONLY one using WiseTime right now
- WiseTime requires manual tag creation for each case (10-15 min per case)
- With 100+ cases, this is unsustainable

**What Bryan Wants:**
1. **Auto-create tags** when a new matter is created in Clio
2. **Tags should include:** 
   - Plaintiff/defendant names
   - Case numbers
   - Opposing counsel names
   - Client names
   - Matter type (racketeering, fraud, etc.)
3. **Pull tag data from:**
   - Clio case dashboard
   - Uploaded documents in Clio (engagement letters, etc.)
4. **WiseTime creates AI summary** of work done
5. **One-click posting** to Clio at end of day
6. **Track non-billable time** too (YouTube, social media) for management visibility

**NEW REQUIREMENT - Calendar Time Tracking:**
- Calendar entries (meetings, court appearances) should auto-create time entries
- Example: "Immigration discussion" meeting = 30 min billable to that case
- WiseTime doesn't capture phone calls/meetings (nothing happening on computer)
- **Solution Ideas:**
  - Use Microsoft Teams for all calls → transcription → auto-tag
  - Calendar events named with case ID would trigger time capture

---

### Phase 2: Calendar/Deadline Automation

**The Core Problem:**
- Paralegals manually calculate all court deadlines
- When dates change, ALL successive dates must be manually updated
- Old entries stay on calendar even when canceled/moved
- Human error risk is high

**How Court Notifications Work (ECF):**
1. Email comes in from court with:
   - Case number
   - Case name
   - Filing type (e.g., "First Amended Complaint")
   - Date/time submitted
2. Document must be downloaded to see full details
3. Filing type determines deadline rules

**Deadline Rules (Examples Given):**
| Filing Type | Deadline | Notes |
|-------------|----------|-------|
| Complaint served | 33 days to answer | From service date, not email date |
| Motion (standard) | 14 days to respond | |
| Motion (complex) | 30 days to respond | |
| No answer after 33 days | Default at 45 days | |
| Default | File motion on day 46 | |

**Cascade Logic:**
- One date change should AUTO-UPDATE all dependent dates
- Example: 10-day extension → all successive dates move 10 days
- Need reminder rules (e.g., remind 1 week before deadline)

**Where Documents Go:**
- Clio → Documents → Pleadings folder

**Manual Reschedules:**
- Parties can agree to extensions via email
- Paralegal forwards agreement → manually edits calendar
- System should then cascade all dependent dates

---

### Phase 3: AI Document Integration

**Bryan's Chosen Platform: My AI Drive**
- Has existing account, will upgrade to Business
- Allows custom agents with multiple AI models (Claude, Gemini, OpenAI, Groq)
- Can create email triggers
- Can build specialized agents for different tasks

**The Problem:**
- All documents currently in Clio
- My AI Drive needs documents uploaded to it
- Need sync between Clio ↔ My AI Drive
- Cannot have competing document sets

**Goal:**
- Documents uploaded to Clio → auto-upload to My AI Drive
- AI agents can then:
  - Analyze documents
  - Draft new documents
  - Provide summaries
  - Create case analysis

---

## 🔧 TECHNICAL ARCHITECTURE (MKD's Internal Discussion)

### Phase 1 Approach:

**Ryan's Strategy:**
```
Document Upload → Webhook Trigger → Make.com → AI Processing → Airtable (tags) → WiseTime
```

**Key Points:**
- NO backend/server on MKD side for Phase 1
- Use Make.com as middleware
- Store tags in Airtable
- Serverless approach (if Make.com insufficient → use Vercel)
- "Bridge" approach - just transform and pass data

### Phase 2 Approach:

**Ryan's Strategy:**
- Move client to Microsoft Teams for all calls
- Calls get recorded → transcribed → AI analyzes → auto-tag
- Create database of client types and their typical court dates
- Tag calendar events with standardized naming convention
- Use tags to identify and cascade future events

### Phase 3 Approach:

- Read emails via automation
- Based on filing type → schedule calendar invites
- Can potentially be done without external tools (Automate Intel mentioned as alternative)

---

## 📧 ACTION ITEMS

### From Client (Bryan):
- [ ] Create Clio admin account for MKD team
- [ ] Create WiseTime account for MKD team
- [ ] Create Make.com account
- [ ] Share My AI Drive access
- [ ] Provide sample documents (non-confidential case studies)
- [ ] Provide deadline rules document (all filing types and their deadlines)

### From MKD:
- [ ] Roman to send summary email with requirements
- [ ] Victor to watch recording and research integrations
- [ ] Research Clio API for tag creation
- [ ] Research WiseTime API for tag creation
- [ ] Research Make.com integration capabilities
- [ ] Scope Phase 1 in detail by Wednesday (Jan 21)

---

## 📅 NEXT MEETING

**Date:** Wednesday, January 21, 2026
**Time:** 11:00 AM (ET)
**Focus:** Phase 1 scoping and solution presentation

---

## 🔑 IMPORTANT CLIENT NOTES

1. **Bryan is ADHD** - needs reminders, will forget tasks
2. **Courtney Cox** is the gatekeeper - coordinate through her
3. **Bryan wants to be on EVERY call** - this is his top priority
4. **Don't hesitate to ping multiple times** for deliverables
5. **Thursday is completely blocked** for the client

---

## 💡 NEW INFORMATION NOT IN PREVIOUS DOCS

1. **My AI Drive** is the chosen AI platform (not ClauseHound initially)
2. **Courtney Cox** is Bryan's assistant (key contact for coordination)
3. **Filing date vs Email date** - deadlines calculated from FILING date in document, not when email received
4. **33-day answer deadline** (not 30 as mentioned in earlier docs)
5. **Airtable** mentioned as potential tag storage
6. **Microsoft Teams** integration for meeting tracking
7. **Vercel** as backup if Make.com insufficient
8. **Calendar naming convention** is critical for tag matching

---

## ⚠️ QUESTIONS STILL OPEN

1. How exactly does Make.com trigger on Clio document uploads?
2. What's the WiseTime API capability for programmatic tag creation?
3. Can My AI Drive integrate with Clio directly?
4. What's the full list of filing types and their deadline rules?
5. How to handle calendar events that span multiple cases?
6. What's the naming convention standard for calendar entries?

---

*Summary Created: January 20, 2026*
*Next Meeting: January 21, 2026 at 11:00 AM ET*
