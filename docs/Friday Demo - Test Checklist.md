# 🧪 PHASE 1 TESTING CHECKLIST
## Step-by-Step Verification Guide

**Date:** January 26, 2026  
**Updated:** Added 3rd tag for Clio window matching

---

## CURRENT SCOPE

⚠️ **Phase 1 covers NEW MATTERS only.**

| Event Type | Status |
|------------|--------|
| New Matter | ✅ Implemented |
| New Document | ❌ Future Phase |
| New Contact | ❌ Future Phase |

---

## BEFORE YOU START

Make sure you have these credentials ready (see internal password manager — redacted here for public repo):
- **Email:** [demo account email]
- **Password:** [demo account password]

---

## STEP 1: VERIFY ALL ACCOUNTS ARE ACCESSIBLE

### 1.1 Login to Make.com
- [ ] Go to: https://us2.make.com/organization/6344036/dashboard
- [ ] Login with credentials above
- [ ] Confirm you see the scenario "Phase 1 - Clio to WiseTime Tag Automation"

### 1.2 Login to Clio
- [ ] Go to: https://app.clio.com
- [ ] Login with same credentials
- [ ] Confirm you can access Matters section

### 1.3 Login to WiseTime
- [ ] Go to: https://wisetime.com (or check Clio Apps)
- [ ] Login with same credentials
- [ ] Find the Tags section (usually under Settings or Admin)

### 1.4 Login to Airtable
- [ ] Go to: https://airtable.com
- [ ] Login (check credentials)
- [ ] Find the "Legal Automation Hub" base
- [ ] Confirm "Table 1" exists with columns: Matter Name, Matter ID, Client Name, AI Analysis, WiseTime Tag

---

## STEP 2: VERIFY MAKE.COM SCENARIO IS CORRECT

### 2.1 Open the Scenario
- [ ] In Make.com, click on "Phase 1 - Clio to WiseTime Tag Automation"
- [ ] Verify you see **6 modules** in this order:
  1. **Clio - Watch Matters** (trigger)
  2. **OpenAI - Create Completion**
  3. **Airtable - Create Record**
  4. **HTTP - WiseTime Tag 1: Matter ID** (unique identifier)
  5. **HTTP - WiseTime Tag 2: Client + Matter** (compound tag)
  6. **HTTP - WiseTime Tag 3: Client Name** (Clio window matching)

### 2.2 Check Module Connections
- [ ] Click on Module 1 (Clio) → Verify webhook is connected (green checkmark)
- [ ] Click on Module 2 (OpenAI) → Verify "My AI Lawyer" connection is active
- [ ] Click on Module 3 (Airtable) → Verify "My Legal Data" connection is active
- [ ] Click on Module 4 (HTTP) → Verify WiseTime API key is present
- [ ] Click on Module 5 (HTTP) → Verify WiseTime API key is present
- [ ] Click on Module 6 (HTTP) → Verify WiseTime API key is present

### 2.3 Check WiseTime Payloads
- [ ] Module 4: Verify "name" field contains: `{{1.data.id}}`
- [ ] Module 5: Verify "name" field contains: `{{1.data.client.name}} - {{1.data.description}}`
- [ ] Module 6: Verify "name" field contains: `{{1.data.client.name}}`

### 2.4 Turn ON the Scenario
- [ ] Toggle the scenario switch to ON (if not already)
- [ ] Verify it says "Active" or shows green status

---

## STEP 3: CREATE A TEST MATTER IN CLIO

### 3.1 Go to Clio
- [ ] Navigate to Matters → Add New Matter

### 3.2 Fill in Test Data
Use these EXACT values for easy verification:

| Field | Value |
|-------|-------|
| **Client** | Create new: "Test.00001" |
| **Matter Name/Description** | "Property Dispute" |
| **Practice Area** | Any (e.g., "General") |

### 3.3 Save the Matter
- [ ] Click Save/Create
- [ ] Note the Matter ID (visible in URL or matter details)
- [ ] **TIMESTAMP:** _______ (note the time you created it)

---

## STEP 4: VERIFY MAKE.COM TRIGGERED

### 4.1 Check Make.com History
- [ ] Go back to Make.com
- [ ] Click on your scenario
- [ ] Click "History" tab (or execution history)
- [ ] Look for an execution at your timestamp
- [ ] Status should show ✅ (green checkmark) = Success

### 4.2 If Execution Shows Error ❌
- [ ] Click on the failed execution
- [ ] Note which module failed (1, 2, 3, 4, 5, or 6)
- [ ] Read the error message
- [ ] Common issues:
  - Module 1 (Clio): Webhook not connected → Re-register webhook
  - Module 2 (OpenAI): API key issue → Check connection
  - Module 3 (Airtable): Permission issue → Re-authenticate
  - Module 4/5/6 (WiseTime): API key invalid → Verify key in headers

### 4.3 View Execution Details
- [ ] Click on the successful execution
- [ ] Click on each module to see input/output
- [ ] **Module 1 Output:** Should show your matter data
- [ ] **Module 2 Output:** Should show practice area classification
- [ ] **Module 3 Output:** Should show Airtable record ID
- [ ] **Module 4 Output:** Should show WiseTime API response (status 200) - Matter ID tag
- [ ] **Module 5 Output:** Should show WiseTime API response (status 200) - Compound tag
- [ ] **Module 6 Output:** Should show WiseTime API response (status 200) - Client Name tag

---

## STEP 5: VERIFY AIRTABLE RECORD

### 5.1 Open Airtable
- [ ] Go to "Legal Automation Hub" base
- [ ] Open "Table 1"

### 5.2 Find Your Test Record
- [ ] Look for a new row with:
  - **Matter Name:** "Property Dispute"
  - **Client Name:** "Test.00001"
  - **AI Analysis:** Should contain practice area
  - **WiseTime Tag:** "Test.00001 - Property Dispute"

### 5.3 Verify All Fields Populated
- [ ] Matter Name: ✅
- [ ] Matter ID: ✅ (should be a number)
- [ ] Client Name: ✅
- [ ] AI Analysis: ✅
- [ ] WiseTime Tag: ✅

---

## STEP 6: VERIFY WISETIME TAGS (THREE TAGS PER MATTER)

### 6.1 Open WiseTime
- [ ] Go to WiseTime dashboard
- [ ] Navigate to Tags section (Settings → Tags or Admin → Tags)

### 6.2 Find Your Test Tags (ALL THREE)

| Tag # | Search For | Purpose |
|-------|------------|---------|
| Tag 1 | Matter ID number (e.g., "1874755285") | Unique identifier |
| Tag 2 | "Test.00001 - Property Dispute" | Document name matching |
| Tag 3 | "Test.00001" | **Clio window matching** |

### 6.3 Verify Tag Details

**Tag 1 (Matter ID):**
- [ ] Name: `[Matter ID number]`
- [ ] externalId: `clio-matter-id-[number]`

**Tag 2 (Compound):**
- [ ] Name: `Test.00001 - Property Dispute`
- [ ] externalId: `clio-matter-compound-[number]`

**Tag 3 (Client Name):**
- [ ] Name: `Test.00001`
- [ ] externalId: `clio-client-[number]`

### 6.4 Why Three Tags?

| Tag | Purpose | Matches When... |
|-----|---------|-----------------|
| Matter ID | Unique fallback | Files/folders have Matter ID in name |
| Client + Matter | Document matching | Working on "Smith - Property Dispute.docx" |
| **Client Name** | **Clio window matching** | **Browsing the matter in Clio browser** |

---

## STEP 7: TEST CLIO WINDOW TRACKING

### 7.1 Open the Matter in Clio
- [ ] Go to Clio → Matters → Open your test matter
- [ ] Leave the Clio window open for 30+ seconds

### 7.2 Check WiseTime Timeline
- [ ] Open WiseTime timeline (today)
- [ ] Look for time tracked against your matter
- [ ] The Client Name tag should now match the Clio window title!

### 7.3 Verify Matching Works For:
- [ ] ✅ Clio matter page open in browser
- [ ] ✅ Word documents with matter name
- [ ] ✅ Files/folders with Matter ID

---

## TROUBLESHOOTING GUIDE

### Scenario Not Triggering
| Check | Solution |
|-------|----------|
| Scenario turned off | Toggle ON in Make.com |
| Webhook not registered | Click Clio module → Re-register webhook |
| Wrong Clio account | Verify connection in Module 1 |

### OpenAI Module Failing
| Check | Solution |
|-------|----------|
| API key expired | Reconnect OpenAI in Make.com |
| Rate limit hit | Wait 1 minute, try again |
| No response | Check if matter has description |

### Airtable Not Updating
| Check | Solution |
|-------|----------|
| Wrong base | Verify "Legal Automation Hub" selected |
| Permission denied | Re-authenticate Airtable connection |
| Field mismatch | Check column names match |

### WiseTime API Error (Module 4, 5, or 6)
| Check | Solution |
|-------|----------|
| 401 Unauthorized | API key wrong or expired |
| 400 Bad Request | Check JSON payload format |
| 404 Not Found | Wrong API endpoint URL |
| Only 1-2 tags created | Check which module failed |

### Clio Not Being Tracked
| Check | Solution |
|-------|----------|
| Tag 3 not created | Verify Module 6 ran successfully |
| Client name doesn't match | Check if Clio window title contains client name |
| WiseTime desktop not running | Make sure WiseTime app is open |

---

## SUCCESS CRITERIA

For demo, confirm:

- [ ] ✅ New matter in Clio triggers Make.com within 30 seconds
- [ ] ✅ OpenAI correctly classifies the practice area
- [ ] ✅ Airtable record created with all 5 fields populated
- [ ] ✅ **THREE WiseTime tags created:**
  - [ ] Tag 1: Matter ID (unique identifier)
  - [ ] Tag 2: Client + Matter (document matching)
  - [ ] Tag 3: Client Name (Clio window matching)
- [ ] ✅ Time tracked when Clio matter page is open
- [ ] ✅ Time tracked when working on related documents

---

## DEMO SCRIPT

**Opening:**
> "Let me show you the automated time tracking system we've built..."

**Demo:**
1. Create matter in Clio: "Smith.00002 - Divorce Filing"
2. "Within seconds, Make.com detects this..."
3. "AI analyzes the case type..."
4. "Airtable stores the data..."
5. "And WiseTime gets **three tags** automatically"
6. "Now watch - I'll open this matter in Clio..."
7. *Open the matter page, wait 30 seconds*
8. "Check WiseTime - it's already tracking time to this matter!"

**Closing:**
> "This means your team's time is tracked automatically - whether they're working in Clio, Word, or any other application. No manual tagging required."

---

## PHASE 1 vs FUTURE PHASES

| Phase | Trigger | Status |
|-------|---------|--------|
| **Phase 1** | New Matter in Clio | ✅ Complete (3 tags) |
| Phase 2 | New Document uploaded | 🔜 Future |
| Phase 3 | New Contact added | 🔜 Future |

---

*Checklist Updated: January 26, 2026*
*Now includes 3-tag approach for maximum WiseTime coverage*
