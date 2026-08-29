# Phase 1: Findings Summary

We plan to connect Clio to Make.com via webhooks to automate tag creation in WiseTime. When a new matter is created or a document is uploaded in Clio, the system will extract client names, case numbers, and opposing counsel using AI, then sync those as tags to WiseTime automatically.

Our research confirmed that this approach will work. Clio supports webhooks for real-time triggers, WiseTime has API access for programmatic tag creation, and Make.com can orchestrate the entire flow without a custom backend. Airtable will store tags for deduplication and audit trails.

Answer to the client's question: Yes, we can fully automate WiseTime tag setup. No more manual 10-15 minute configuration per case—new matters will automatically get their tags, which means the 100+ existing cases can be bulk-imported in one afternoon, and all future cases will be handled automatically.
