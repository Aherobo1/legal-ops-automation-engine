# Phase 1: Revenue Guardian — AI Time Capture & Automated Billing

## 1. Overview

**Phase Name:** Revenue Guardian
**Objective:** Recover lost billable hours by automating time capture, classification, and billing with minimal attorney intervention.

Law firms typically lose 10–30% of billable time due to delayed or incomplete manual time entry. Phase 1 addresses this problem by integrating WiseTime, Clio, and AI-based tagging to ensure all work activity is accurately logged and billed.

This phase introduces no custom backend infrastructure and leverages existing best-in-class tools, acting as an intelligent middleware layer.

## 2. Goals & Success Criteria

**Goals**
- Capture all billable activity automatically
- Eliminate manual case tagging in WiseTime
- Generate accurate, consistent billing narratives
- Reduce daily time-entry effort to under 2 minutes per attorney

**Success Criteria**
- ≥90% of work activity auto-classified to a case
- Daily WiseTime summaries auto-generated
- Time entries successfully posted to Clio without re-entry
- Measurable increase in captured billable hours

## 3. In-Scope vs Out-of-Scope

**In Scope (Phase 1)**
- WiseTime ↔ Clio integration
- AI-based tag extraction from case documents
- Automated tag management
- Automated draft time entries
- Posting time entries to Clio

**Out of Scope (Future Phases)**
- Calendar automation (Phase 2)
- Court deadline computation
- Email-based docketing
- Document drafting or legal analysis
- Billing approval workflows

## 4. High-Level Architecture

**Tools Used**
- Clio (Case & Billing Management)
- WiseTime (Activity Tracking)
- Make.com (Automation Orchestration)
- AI Models (OpenAI / Claude)
- Airtable (Tag Registry)

The system operates as an event-driven pipeline triggered by Clio activity and document uploads.

## 5. End-to-End Workflow

**Step 1: Case Activity Trigger**

Events in Clio trigger automation: new matter created, new document uploaded, new contact added. Make.com receives the webhook and fetches relevant case metadata.

**Step 2: AI Tag Extraction**

AI reads engagement letters, pleadings, discovery documents, and case metadata. Extracted entities include client names, plaintiff/defendant names, opposing counsel, case numbers, and common aliases.

Example AI output:

```json
{
  "matter_id": "590-HOLDINGS",
  "tags": [
    "Jason Brooks",
    "590 Holdings",
    "Courtney Cox",
    "Case No. 23-CV-4412"
  ]
}
```

**Step 3: Tag Registry (Airtable)**

Extracted tags are stored in Airtable as the single source of truth. Each record contains Matter ID, Tag Type (client, party, counsel, case number), Tag Value, and Timestamp. This allows auditing, editing, and reuse without rebuilding logic.

**Step 4: WiseTime Tag Utilization**

WiseTime monitors applications, documents, emails, and web activity. Using the AI-generated tags, WiseTime automatically matches activity to matters, measures active time, and drafts billing narratives. Attorneys only review and confirm.

**Step 5: Posting to Clio**

Approved WiseTime entries are automatically posted to Clio with correct matter assignment, rounded billing increments, and clean, consistent descriptions. No duplicate entry or re-typing required.

## 6. Data & Security Considerations

- No client data stored outside approved tools
- Airtable contains metadata only (no documents)
- AI processing limited to document text required for tagging
- Access controlled via admin-level permissions

## 7. Implementation Timeline

- **Release 1 (2 weeks):** Clio & WiseTime integration via Make.com, AI tag extraction logic, Airtable schema setup, initial testing
- **Release 2 (1 week):** Attorney & staff training, pilot rollout, go-live
- **Release 3 (1 week):** Monitoring, tag accuracy refinement, performance optimization

## 8. Deliverables

**Technical:** Make.com automation scenarios, AI extraction prompts, JSON schemas, Airtable base, integration documentation

**Operational:** Tag taxonomy, SOP for attorneys, admin override procedures, monitoring checklist

---

# Phase 2: Strategic Docket — Automated Rules-Based Calendaring

## 1. Overview

**Phase Name:** Strategic Docket
**Objective:** Eliminate missed deadlines and manual calendaring by automatically detecting court events and generating rule-based deadlines across firm calendars.

Phase 2 transforms court notifications, filings, and procedural events into automatically managed calendar timelines. It removes dependency on paralegal calculations and ensures that all deadlines are consistently applied, updated, and visible firm-wide.

This phase builds on Phase 1's tagging and matter intelligence and introduces a rules-driven calendaring engine.

## 2. Goals & Success Criteria

**Goals**
- Automatically detect court filings and procedural events
- Generate all required deadlines from a single triggering event
- Maintain synchronized calendars across Clio and Outlook
- Ensure deadline changes cascade correctly

**Success Criteria**
- 100% of court filing emails result in calendar events
- Zero missed statutory deadlines
- All deadline chains auto-adjust when a base date changes
- Reduced paralegal calendaring effort by >70%

## 3. In-Scope vs Out-of-Scope

**In Scope (Phase 2)**
- Court email (ECF) parsing
- Procedural rules engine
- Automated deadline generation
- Cascading calendar updates
- Clio & Outlook calendar synchronization

**Out of Scope (Future Phase)**
- Legal document drafting (Phase 3)
- Motion analysis or recommendations
- Litigation strategy decisions
- Court e-filing submission

## 4. High-Level Architecture

**Tools Used**
- Outlook / Firm Email
- Make.com (Event Orchestration)
- AI Models (Event classification)
- Rules Engine (procedural logic)
- Clio Calendar
- Outlook Calendar

The system operates on event-driven docket intelligence, where one filing triggers an entire procedural timeline.

## 5. End-to-End Workflow

**Step 1: Court Email Detection**

The system monitors a designated inbox or folder for court notifications (e.g., ECF filings). Detected information includes case number, case name, filing type (Complaint, Motion, Order, etc.), and filing date & time.

**Step 2: AI Event Classification**

AI classifies the filing into a procedural category, such as Complaint Filed, Motion Filed, Order Issued, or Trial Date Set.

Example AI output:

```json
{
  "event_type": "Complaint Filed",
  "filing_date": "2026-03-14",
  "case_id": "23-CV-4412"
}
```

**Step 3: Rules Engine Execution**

The rules engine maps the detected event to predefined procedural rules. Example rules: Answer Due → Filing Date + 33 days; Default Check → Filing Date + 45 days; Motion Response → Filing Date + 14 or 30 days. Rules can be jurisdiction- and matter-type specific.

**Step 4: Calendar Generation**

From a single filing, the system generates a deadline chain, including a primary deadline (e.g., Answer Due), reminder deadlines (7 days before, 1 day before), and secondary procedural deadlines. Each calendar entry includes case name & ID, deadline type, responsible party, and auto-reminders.

**Step 5: Calendar Synchronization**

All generated deadlines are automatically synced to the firm-wide Clio calendar and individual attorney Outlook calendars, ensuring unified visibility and accountability.

**Step 6: Cascading Updates**

If a base deadline changes (e.g., extension granted), the primary date is updated manually or automatically, all dependent deadlines shift accordingly, and obsolete deadlines are removed. No manual recalculation required.

## 6. Exception Handling

- Manual overrides allowed with audit trail
- Non-standard filings flagged for review
- AI confidence thresholds trigger human validation

## 7. Data & Security Considerations

- Emails processed only for docket-relevant metadata
- No alteration of original court documents
- All changes logged for auditability
- Role-based calendar permissions enforced

## 8. Implementation Timeline

- **Release 1 (2 weeks):** Court email parsing setup, event classification prompts, rules engine configuration, mock filing tests
- **Release 2 (1 week):** Staff training, live calendar activation, controlled rollout
- **Release 3 (1 week):** Accuracy monitoring, rule refinements, jurisdiction expansion

## 9. Deliverables

**Technical:** Email parsing workflows, AI classification prompts, procedural rules library, calendar sync logic

**Operational:** Procedural rules documentation, SOP for deadline overrides, escalation & audit process
