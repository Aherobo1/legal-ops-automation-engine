# 🎯 EXPLANATION DOCUMENT: Bryan Henderson Project - Super Simple Overview

## What Are We Building? (In Plain English)

**We're building a "smart assistant system" for a law firm that does 4 main things:**

---

### 1️⃣ **REVENUE GUARDIAN - Auto Time Tracker**
**Problem:** Lawyers forget to log their work time → Firm loses 10-30% of money they should be billing clients.

**Solution:** 
- WiseTime watches what lawyers do on their computers (emails, documents, etc.)
- AI automatically creates "tags" for each case (client names, case numbers, opposing counsel)
- Tags are pulled from Clio documents automatically (no manual setup!)
- At end of day, lawyer reviews AI-generated summary and clicks to post to billing

**Think of it like:** A Fitbit for billing that knows which "workout" (case) you're doing automatically.

**NEW from Discovery Call:**
- Also track CALENDAR events (meetings, court appearances) as billable time
- Track non-billable activity (YouTube, social media) for management visibility
- Only Bryan currently uses WiseTime - will roll out to all 12 attorneys

---

### 2️⃣ **STRATEGIC DOCKET - Auto Calendar System**
**Problem:** When court sends emails saying "Complaint filed on Case X," someone has to manually:
- Read the email
- Download the document to see filing date
- Calculate "okay, so response is due in 33 days, that's [date]"
- Add it to calendar
- Calculate ALL dependent deadlines (default date, motion filing date, etc.)
- When anything changes, manually update EVERYTHING

**Solution:** AI reads court emails automatically, downloads documents, extracts the FILING DATE (not email date!), calculates ALL the deadlines based on rules, and puts them on the calendar automatically. When one date changes, all dependent dates cascade.

**Think of it like:** A smart paralegal that reads all court emails, knows all the deadline rules, and automatically manages the entire calendar chain.

**Key Deadline Rules (from call):**
- Complaint served → 33 days to answer
- No answer by day 45 → Default
- Day 46 → File default motion
- Motions → 14 or 30 days to respond (depending on type)

---

### 3️⃣ **GROWTH GATEKEEPER - Smart Intake Filter**
**Problem:** Partners waste time talking to potential clients who turn out to be "bad fits" (case too small, wrong type, etc.)

**Solution:** When new clients fill out online forms, AI analyzes their case and documents to determine:
- Is this a "whale" (big, valuable case)?
- Should this be referred elsewhere?
- Is this worth a partner's time?

**Think of it like:** A smart bouncer at a club that lets the VIPs through and politely redirects others.

---

### 4️⃣ **SECURE AI DRAFTING - My AI Drive Integration (The "Firm Brain")**

**UPDATE: Client is using My AI Drive (not ClauseHound initially)**

**Problem:** 
- Lawyers spend hours drafting the same types of documents over and over
- Generic AI (like ChatGPT) can "hallucinate" - make up fake case citations → DISASTER in court
- Documents are in Clio but AI tools need their own copies

**Solution:** My AI Drive platform that:
- Creates custom AI agents for different tasks
- Uses multiple AI models (Claude, Gemini, OpenAI, Groq)
- Syncs documents from Clio automatically
- Can analyze documents, draft new ones, create summaries

**Think of it like:** A super-smart legal assistant with access to all firm documents that can help draft, analyze, and summarize - using whichever AI brain works best for each task.

---

## 🏢 Who Is The Client?

| Detail | Info |
|--------|------|
| **Firm Name** | Guilmette Henderson |
| **Partners** | Bryan Henderson & Tim Guilmette |
| **Size** | 12 attorneys + staff |
| **Location** | Atlanta, GA |
| **Specialty** | Complex civil litigation (racketeering, real estate disputes) |
| **Vibe** | "Tough, Tactical, Trusted" - Bryan is ex-prosecutor/ATF, Tim is ex-Special Forces |
| **Case Volume** | ~100 total cases (50 each partner), but cases are COMPLEX with lots of documents/defendants |

### Key Contacts:
| Person | Role | Notes |
|--------|------|-------|
| **Bryan Henderson** | Partner, Decision Maker | ADHD - needs reminders, sends late-night emails |
| **Tim Guilmette** | Partner | Less tech-savvy |
| **Courtney Cox** | Bryan's Assistant | **KEY CONTACT** - coordinate through her |

---

## 🔧 Current Tech Stack (What They Already Use)

| Tool | What It Does | Status |
|------|--------------|--------|
| **Clio** | Case management, billing, document storage | Main system - underutilized |
| **Clio Grow** | Client intake forms | Has it, want to enhance |
| **WiseTime** | Time tracking software | Only Bryan uses it currently |
| **Microsoft Outlook** | Email & Calendar | Need to integrate for court emails |
| **My AI Drive** | AI platform with custom agents | Bryan's chosen AI tool |
| **Claude (Team)** | AI assistant | Currently using |
| **Lexis AI+** | Legal research | Using Protege feature |
| **Notion** | Project management | Using poorly |

### NEW Tools to Set Up:
| Tool | Purpose |
|------|---------|
| **Make.com** | Automation middleware (connects everything) |
| **Airtable** | Tag storage database |

---

## 🏗️ Technical Approach (Simple Version)

**We're NOT building a server/backend!**

Instead, we're using **Make.com** as the "glue" that connects everything:

```
Clio → Make.com → AI → Airtable → WiseTime → Clio
        (the glue)
```

If Make.com can't handle something complex, we use **Vercel** (serverless functions) as backup.

---

## 📅 Timeline

| Phase | Duration | What Happens |
|-------|----------|--------------|
| **Phase 1:** Revenue Guardian | ~4 weeks | Make.com + WiseTime + Clio integration, auto-tagging |
| **Phase 2:** Strategic Docket | ~4 weeks | Email parser, deadline rules, auto-calendaring |
| **Phase 3:** Growth Gatekeeper | ~4 weeks | Dynamic intake forms, AI case triage |
| **My AI Drive Integration** | Parallel | Document sync, custom agents |

---

## 💡 The Big Picture

**Before:** Partners drowning in admin work, losing money, risking missed deadlines, wasting time on bad leads, reinventing the wheel on documents.

**After:** Automated "Command Center" where:
- Time is captured automatically → More revenue
- Deadlines are never missed → No malpractice risk
- Bad leads filtered out → Partners focus on real work
- Document drafting is faster and safer → Better work product

---

## ⚠️ Critical Requirements

1. **ZERO HALLUCINATION POLICY** - Any AI must NEVER make up citations or facts
2. **SOC2 Compliant** - All tools must meet legal security standards
3. **Transparent AI** - Clients must know when they're talking to AI (not pretending to be human)
4. **Plug-and-Play** - Partners are "not tech-savvy" - system must be easy to use
5. **Filing Date Accuracy** - Deadlines calculated from DOCUMENT filing date, not email date

---

## 📅 Next Steps

| Date | Event |
|------|-------|
| **Jan 20, 2026** | Discovery call completed ✅ |
| **Jan 21, 2026** | Phase 1 scoping meeting (11 AM ET) |
| **Pending** | Receive Clio, WiseTime, Make.com access from Bryan |

---

*Document Created: January 16, 2026*
*Updated: January 20, 2026 (post-discovery call)*
*For: MKD Projects Team - Discovery Meeting Prep*
