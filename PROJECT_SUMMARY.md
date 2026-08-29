# Project Summary

## The Problem

Law firms typically lose 10–30% of billable time because attorneys enter time manually, late, or incompletely. Case tagging, document filing, and deadline tracking are also manual and error-prone. This project automates that entire chain for a mid-size law firm using Clio (practice management) and WiseTime (passive activity tracking).

## The Solution

An event-driven middleware layer, delivered in phases:

### Phase 1 — Revenue Guardian (AI Time Capture & Automated Billing)
- Clio events (new matter / document / contact) trigger automation via webhooks.
- AI reads engagement letters, pleadings, and discovery documents to extract client names, party names, opposing counsel, and case numbers.
- Extracted tags are registered (Airtable in the no-code path; direct API calls in the coded path) and pushed to WiseTime.
- WiseTime passively tracks attorney activity (documents, apps, email) and matches it to the correct matter using those tags, drafting billing narratives automatically.
- Approved time entries post back to Clio — no manual re-entry.
- **Target outcome:** ≥90% of billable activity auto-classified, daily attorney time-entry effort under 2 minutes.

### Phase 2 — Strategic Docket (Automated Rules-Based Calendaring)
- Monitors a firm inbox for court notifications (ECF filings).
- AI classifies each filing (Complaint, Motion, Order, Trial Date, etc.).
- A jurisdiction-aware rules engine computes the full deadline chain from a single filing (e.g., Answer Due = filing date + 33 days), including reminders.
- Deadlines sync to both Clio and Outlook calendars and cascade automatically when a base date changes.
- **Target outcome:** zero missed statutory deadlines, >70% reduction in manual paralegal calendaring effort.

Full spec for both phases: [`docs/Phase 1 and 2 - Revenue Guardian and Strategic Docket Overview.md`](docs/Phase%201%20and%202%20-%20Revenue%20Guardian%20and%20Strategic%20Docket%20Overview.md).

## What's Actually Built (this repo)

| Component | Stack | Role |
|---|---|---|
| `api/` | Python / Flask | Document OCR + AI extraction, legal deadline engine (Georgia rules), WiseTime tag validation/creation |
| `automation/` | Node.js | Clio OAuth, webhook lifecycle management, event routing, document renaming, WiseTime tag posting |
| `automations/make-blueprints/` | Make.com (no-code) | Lighter-weight scenarios for contact watching, document renaming, and new-matter tagging, usable without deploying a backend |

Both `api/` and `automation/` were originally developed and deployed as separate git repositories; they're combined here into one project.

## How This Repo Is Organized

- **`api/`, `automation/`** — the two runnable services (see [README.md](README.md) for setup).
- **`automations/make-blueprints/`** — exported Make.com scenarios.
- **`docs/`** — the full delivery record: discovery notes, requirements, architecture explanations, phase-by-phase implementation guides, deployment guide, and test checklist.

## Notes on What Isn't Here

Real client discovery-call transcripts, signed client releases, and a real court filing with actual litigant names/case numbers existed in the original working folder but were deliberately excluded from this repo (and never committed to its git history) — see the "What Was Left Out" section of [README.md](README.md).
