# 🚨 URGENT DEPLOYMENT GUIDE - Phase 1 Complete
## Deadline: 9:00 AM Today

---

## WHAT YOU HAVE (3 Scenarios)

| # | Scenario | File | Purpose |
|---|----------|------|---------|
| 1 | **New Matters** | `Phase1-Airtable-Fix.blueprint.json` | Creates WiseTime tags when new matters are added |
| 2 | **Document Renamer** | `Clio Document Renamer.blueprint.json` | Auto-prepends Matter ID to uploaded docs |
| 3 | **New Contacts** | `Clio Contact Watcher.blueprint.json` | Creates WiseTime tags for new contacts |

---

## 🔴 WHY YOUR DOCUMENT RENAMER WASN'T WORKING

**The Problem:** Missing FILTERS between modules

Your scenario had:
```
Module 1 → Module 2 → Module 4 → Module 5
(no filters = data flow breaks)
```

**The Fix (already applied):**
```
Module 1 → [FILTER: Has Matter] → Module 2 → [FILTER: Not Renamed] → Module 4 → Module 5
```

**Filter 1:** Only process documents that ARE attached to a matter
**Filter 2:** Skip if filename already starts with Matter ID (prevents infinite loop)

---

## ⚡ RAPID DEPLOYMENT (Do This NOW)

### Step 1: Delete the broken scenario in Make.com
1. Go to `us2.make.com/1793198/scenarios/4046561`
2. Click the `...` menu → **Delete scenario**

### Step 2: Import the FIXED Document Renamer
1. Go to **Scenarios** → **Create a new scenario**
2. Click the `...` (three dots) at bottom → **Import Blueprint**
3. Upload: `Clio Document Renamer.blueprint.json`
4. Click **Save**

### Step 3: Re-map the connections (CRITICAL)
After import, you MUST re-authorize:
1. **Module 1 (Watch Documents):** Click → Select "My Clio Manage connection"
2. **Module 2 (Get Matter):** Click → Select "My Clio Manage connection"  
3. **Module 4 (Make API Call):** Click → Select "My Clio Manage connection"
4. **Module 5 (HTTP):** Already configured (no connection needed)

### Step 4: ADD THE FILTERS MANUALLY (Make.com may not import them)
If you don't see the filters on the connecting lines:

**Filter between Module 1 and Module 2:**
1. Click the dotted line between Module 1 and Module 2
2. Label: `Has Matter Association`
3. Condition: `{{1.matter.id}}` → **Exists**

**Filter between Module 2 and Module 4:**
1. Click the dotted line between Module 2 and Module 4
2. Label: `Not Already Renamed`
3. Condition: `{{1.name}}` → **Does not start with** → `{{2.display_number}}`

### Step 5: Turn it ON
1. Click **Save**
2. Toggle the switch to **ON**
3. Set schedule: **Every 15 minutes** (or Immediately if using webhooks)

---

## 🆕 IMPORT THE CONTACT WATCHER

1. **Create new scenario** in Make.com
2. **Import:** `Clio Contact Watcher.blueprint.json`
3. **Re-map connections:**
   - Module 1: Clio connection
   - Module 2: Airtable connection
   - Module 5: Already configured (HTTP)
4. **Turn ON**

---

## 🧪 QUICK TEST CHECKLIST

### Test Document Renamer:
- [ ] Upload a file called `TestDoc.docx` to any matter in Clio
- [ ] Wait 1-2 minutes (or click "Run Once")
- [ ] Refresh Clio - filename should be `[MatterID] - TestDoc.docx`
- [ ] Check WiseTime tags - should see the new document tag

### Test Contact Watcher:
- [ ] Create a new contact in Clio
- [ ] Wait for scenario to run
- [ ] Check Airtable - new row should appear
- [ ] Check WiseTime - contact name tag should exist

### Test New Matters (existing scenario):
- [ ] Create a new matter in Clio
- [ ] Check Airtable - matter should appear
- [ ] Check WiseTime - Matter ID tag + Client-Matter tag should exist

---

## 🎯 HOW WISETIME TRACKING NOW WORKS

### Scenario: User downloads "Smith Contract.docx" from Clio

**Before your automation:**
- File downloads as: `Smith Contract.docx`
- WiseTime sees: "Smith Contract.docx" in Word
- WiseTime: ❌ No match (doesn't know which matter)

**After your automation:**
- File downloads as: `1874755285 - Smith Contract.docx`
- WiseTime sees: "1874755285 - Smith Contract.docx" in Word
- WiseTime: ✅ MATCHES tag "1874755285" → Tracks to correct matter!

### Why this works:
1. **Clio renames the file** when uploaded (via your scenario)
2. **When downloaded**, the file keeps the new name with Matter ID
3. **WiseTime's desktop app** sees the Matter ID in the filename
4. **Auto-tracks** because Matter ID matches an existing tag

---

## 🔧 TROUBLESHOOTING

### "Only Module 1 shows green"
**Cause:** The document has no matter association, OR it's already renamed.
**Fix:** 
1. Check the execution history - look for "filtered out" messages
2. Upload a NEW file (not a re-upload)
3. Make sure the file is uploaded TO A MATTER (not just to Clio root)

### "Module 2 fails"
**Cause:** Matter ID is null/empty
**Fix:** The "Has Matter Association" filter should catch this - re-add the filter

### "Module 4 fails with 400 error"
**Cause:** Clio API issue - usually the document ID or name is invalid
**Fix:** Check the body JSON is correctly formed

### "WiseTime tag not created"
**Cause:** API key issue or duplicate tag
**Fix:** Check HTTP response - 409 = tag already exists (that's OK)

---

## 📋 COMPLETE PHASE 1 CHECKLIST

- [ ] **Scenario 1:** New Matters → WiseTime Tags ✅
- [ ] **Scenario 2:** Document Renamer → Auto-prepend Matter ID ✅  
- [ ] **Scenario 3:** Contact Watcher → WiseTime Tags ✅
- [ ] All scenarios **turned ON**
- [ ] All connections **re-authorized**
- [ ] All filters **in place**
- [ ] Test each scenario with **Run Once**
- [ ] Verify **Airtable** records appear
- [ ] Verify **WiseTime** tags appear

---

## 🎬 DEMO SCRIPT FOR CLIENT

1. "Let me create a new matter in Clio..." → Show WiseTime tag appears
2. "Now I'll upload a document to this matter..." → Show filename auto-renames
3. "If I download this file and open it locally in Word..." → Show WiseTime tracks it
4. "The Matter ID in the filename is the magic - WiseTime matches it automatically"

---

**You've got this! Import, connect, filter, test, GO!** 🚀
