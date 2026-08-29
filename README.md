# Legal Ops Automation Engine

AI-driven middleware that connects **Clio** (legal practice management) and **WiseTime** (activity/time tracking) to automatically capture billable time, tag matters, extract data from legal documents, and compute litigation deadlines — closing the gap where law firms typically lose 10–30% of billable hours to manual, delayed, or incomplete time entry.

See [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) for the business-level pitch, and [docs/](docs/) for the full discovery, requirements, and phase-by-phase implementation record.

## Project Structure

```text
legal-ops-automation-engine/
├── README.md
├── PROJECT_SUMMARY.md
├── api/                       Python Flask API — document analysis, deadline engine, WiseTime tagging
│   ├── api.py
│   ├── requirements.txt
│   ├── setup-server.sh
│   ├── setup-ssl.sh
│   ├── services/
│   │   ├── ai_extractor.py
│   │   ├── time_engine.py
│   │   └── wisetime.py
│   └── tests/
│       └── test_time_engine.py
├── automation/                Node.js layer — Clio OAuth, webhooks, event routing
│   ├── index.js
│   ├── automation-bootstrap.js
│   ├── POSTMAN_COLLECTION.json
│   ├── contact.json                (sample Clio payload)
│   ├── related_contacts.json       (sample Clio payload)
│   ├── helpers/
│   │   ├── config.js
│   │   ├── get-auth-url.js
│   │   ├── oauth-exchange.js
│   │   ├── oauth-refresh.js
│   │   └── webhook-manager.js
│   ├── services/
│   │   ├── clio.service.js
│   │   └── webhook.service.js
│   └── webhook_routes/
│       ├── index.js
│       ├── clio-webhook.js
│       └── webhook-management.js
├── automations/make-blueprints/   Make.com scenario exports
│   ├── Clio Contact Watcher.blueprint.json
│   ├── Clio Document Renamer.blueprint.json
│   ├── Integration Clio Manage, HTTP.blueprint.json
│   ├── Phase1-Airtable-Fix.blueprint.json
│   ├── Phase1-Clio-WiseTime-Integration.blueprint.json
│   └── Phase1-FIXED.blueprint.json
└── docs/                       Discovery, requirements, and implementation record
```

## System Architecture

1. Clio emits matter, document, or contact events.
2. The Node `automation/` layer verifies and stores webhook configuration, then fetches full Clio data when needed.
3. The Python `api/` service extracts text from uploaded files or structured matter payloads (OCR + AI).
4. AI-assisted logic identifies legal entities, deadlines, and document-derived tags.
5. Tags are checked against WiseTime and created only when they don't already exist.
6. Approved WiseTime time entries post back to Clio with correct matter assignment.
7. Deployment scripts place the Python API behind Gunicorn, Nginx, and optional SSL.

Three parallel channels currently drive automation:

- **Node automation service** (`automation/`) — the primary always-on webhook receiver and Clio integration layer.
- **Python API** (`api/`) — document/deadline intelligence, called by the automation layer or invoked directly.
- **Make.com scenarios** (`automations/make-blueprints/`) — no-code automations for contact watching, document renaming, and Clio↔WiseTime↔Airtable sync, used where a full backend deploy isn't warranted.

## Python API (`api/`)

Flask app in `api/api.py`, with Swagger documentation.

**Endpoints**
- `GET /` — health check and endpoint index
- `POST /process-matter` — accepts structured Clio matter JSON, generates WiseTime tags
- `POST /process-document` — accepts multipart file uploads, extracts tags from PDFs, DOCX, and images
- `POST /calculate-deadlines` — runs the legal deadline engine for structured deadline payloads
- `POST /classify-event` — classifies raw legal text into a structured event payload

**Services**
- `services/ai_extractor.py` — file extraction, OCR, AI-assisted document interpretation
- `services/time_engine.py` — deadline rules, including Georgia holiday/weekend roll-forward logic
- `services/wisetime.py` — WiseTime tag validation and creation

**Tests**
- `tests/test_time_engine.py` — weekend/holiday roll-forward, complaint/summary-judgment/discovery timelines, mocked event classification

**Setup**

```bash
cd api
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
export GEMINI_API_KEY=...
export WISETIME_API_KEY=...
flask run   # or gunicorn for production, see setup-server.sh
```

`setup-server.sh` and `setup-ssl.sh` target Ubuntu/Debian with Nginx, Gunicorn, Tesseract, and Poppler.

## Node Automation (`automation/`)

Handles Clio connectivity and webhook lifecycle management.

- `services/clio.service.js` — main Clio + WiseTime integration layer (matter/document/contact event handling, document renaming, tag generation)
- `webhook_routes/clio-webhook.js` — incoming webhook receiver, routes events by model/action
- `webhook_routes/webhook-management.js` — webhook CRUD, activation, extension, bulk creation
- `helpers/config.js` — reads/writes local `env.json` and `tokens.json` (both gitignored)
- `helpers/get-auth-url.js`, `oauth-exchange.js`, `oauth-refresh.js` — Clio OAuth flow

**Setup**

There is no committed `package.json` in this snapshot. Install the runtime dependencies directly:

```bash
cd automation
npm install express axios form-data
```

Create a local `env.json` (gitignored, never commit) with:

```json
{
  "PORT": 3000,
  "CLIO_CLIENT_ID": "...",
  "CLIO_CLIENT_SECRET": "...",
  "CLIO_ACCESS_TOKEN": "...",
  "CLIO_REFRESH_TOKEN": "...",
  "CLIO_APP_ID": "...",
  "WEBHOOK_URL": "...",
  "REDIRECT_URI": "...",
  "WISETIME_API_KEY": "...",
  "WISETIME_API_URL": "https://wisetime.com/connect/api/tag"
}
```

`tokens.json` and `webhook-secrets.json` are created at runtime and are also gitignored.

## Make.com Blueprints (`automations/make-blueprints/`)

No-code Make.com scenario exports for teams that want to run parts of this without deploying the backend:

- **Clio Contact Watcher** — creates WiseTime tags for new Clio contacts
- **Clio Document Renamer** — auto-prepends Matter ID to uploaded documents so WiseTime's desktop tracker can match them
- **Integration Clio Manage, HTTP** — general Clio↔HTTP integration scenario
- **Phase1-Airtable-Fix / Phase1-Clio-WiseTime-Integration / Phase1-FIXED** — new-matter → WiseTime tag creation scenarios, with the fixed/current version in `Phase1-FIXED.blueprint.json`

Import via Make.com → Scenarios → Create a new scenario → Import Blueprint. Connections must be re-authorized after import — see `docs/URGENT-Deployment-Guide.md`.

## Environment & Secrets

Configuration is read from `.env` (Python) and `env.json` / `tokens.json` (Node) — none of these are committed. Keys referenced across the codebase:

`GEMINI_API_KEY`, `OPENAI_API_KEY`, `WISETIME_API_KEY`, `WISETIME_API_URL`, `CLIO_CLIENT_ID`, `CLIO_CLIENT_SECRET`, `CLIO_ACCESS_TOKEN`, `CLIO_REFRESH_TOKEN`, `REDIRECT_URI`.

**Rotate before/after making this repo public:** a WiseTime API key was previously hardcoded in `automation/services/clio.service.js`; it has been changed here to read from `config.getEnv("WISETIME_API_KEY")`, but the original key was live in earlier commits of the source project and should be rotated in WiseTime regardless.

## Documentation (`docs/`)

Recommended reading order to understand the project:

1. `AI Engineer Project Summary & Requirements.md`
2. `AI Engineer Technical Requirements - UPDATED.md`
3. `Explanation Document - Simple Project Overview.md`
4. `Phase 1 and 2 - Revenue Guardian and Strategic Docket Overview.md`
5. `Phase 1 - Architecture Deep Dive & Webhook Explanation.md`
6. `Phase 1 - Complete Implementation Guide.md`
7. `Phase 2 - Complete Implementation Guide.md`
8. `URGENT-Deployment-Guide.md`

Also included: setup checklist, discovery call/meeting notes, module breakdown, findings summary, and the demo test checklist.

## What Was Left Out of This Repo

This repo is a cleaned-up, reorganized copy prepared for a public GitHub push. The following were intentionally excluded because they contain live secrets or real client/case data, and are **not** present anywhere in this repo or its history:

- `.env`, `env.json`, `tokens.json`, `webhook-secrets.json` — live credentials
- Client discovery-call transcripts (raw recordings/transcriptions)
- Signed client release documents
- `document.json` and a court "Notice of Hearing" PDF — real litigation case data (real plaintiffs, defendants, case number, judge)
- A demo account password that was previously written in plain text in the test checklist (redacted here, rotate it if not already done)

The original, unfiltered project workspace remains on local disk; it was not modified or deleted.
