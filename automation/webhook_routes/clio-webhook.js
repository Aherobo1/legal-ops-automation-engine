const express = require("express");
const webhookService = require("../services/webhook.service");
const clioService = require("../services/clio.service");
const { handleCallback, loadTokens } = require("../helpers/oauth-exchange");

module.exports = (app) => {
  const router = express.Router();

  /**
   * Main webhook endpoint
   */
  router.post("/webhook", async (req, res) => {
    const hookSecret = req.headers["x-hook-secret"];
    const hookSignature = req.headers["x-hook-signature"];
    const hookModel = req.headers["x-hook-model"];
    const hookAction = req.headers["x-hook-action"];

    // Get webhook_id from correct location
    const webhookId = req.body.meta?.webhook_id || req.body.webhook_id || req.headers["x-hook-id"] || req.query.webhook_id;

    try {
      // STEP 1: Initial webhook verification
      if (hookSecret && !hookSignature) {
        webhookService.setWebhookSecret(webhookId, hookSecret);

        console.log("Webhook verified", webhookId);

        res.status(200).json({
          message: "Webhook verified",
          webhook_id: webhookId
        });

        return;
      }

      // STEP 2: Verify signature for actual webhook events (commented out for now)
      if (hookSignature) {
        const storedSecret = webhookService.getWebhookSecret(webhookId);

        if (!storedSecret) {
          console.error(`No secret found for webhook ${webhookId}`);
          console.log("Available webhooks:", webhookService.getAllWebhookIds());
          return res.status(403).json({ error: "Unknown webhook" });
        }

        const rawBody = JSON.stringify(req.body);
        const isValid = webhookService.verifySignature(storedSecret, rawBody, hookSignature);

        if (!isValid) {
          console.error("Invalid signature for webhook event");
          return res.status(403).json({ error: "Invalid signature" });
        }

        console.log("Signature verified successfully");
      }

      // STEP 3: Process the webhook event
      const model = hookModel || req.body.meta?.model || "Document";
      const action = hookAction || req.body.meta?.event;
      const data = req.body.data || req.body;

      console.log(req.body);

      // Process the event asynchronously
      res.status(200).json({
        message: "Webhook received",
        received_at: new Date().toISOString()
      });

      // Process webhook event after responding
      await handleWebhookEvent(model, action, data);
    } catch (error) {
      console.error("Error processing webhook:", error);
      // Still return 200 to avoid retries for permanent errors
      res.status(200).json({ error: "Processing error" });
    }
  });

  /**
   * Process different types of webhook events
   */
  async function handleWebhookEvent(model, action, data) {
    const eventType = `${model.toLowerCase()}.${action}`;
    console.log(`[handleWebhookEvent] ========== WEBHOOK EVENT START ==========`);
    console.log(`[handleWebhookEvent] Event Type: ${eventType}`);
    console.log(`[handleWebhookEvent] Model: ${model}`);
    console.log(`[handleWebhookEvent] Action: ${action}`);
    console.log(`[handleWebhookEvent] Data:`, JSON.stringify(data, null, 2));
    console.log(`[handleWebhookEvent] Timestamp: ${new Date().toISOString()}`);

    try {
      switch (eventType) {
        case "document.created":
        case "document.updated":
          console.log(`[handleWebhookEvent] Routing to handleDocumentEvent`);
          await handleDocumentEvent(action, data);
          break;

        case "matter.created":
          console.log(`[handleWebhookEvent] New matter created: ${data.id}`);
          console.log(`[handleWebhookEvent] Routing to handleMatterCreatedEvent`);
          await handleMatterCreatedEvent(data);
          break;

        case "matter.updated":
          console.log(`[handleWebhookEvent] Matter updated: ${data.display_number}`);
          break;

        case "contact.created":
          console.log(`[handleWebhookEvent] New contact created: ${data.name}`);
          break;

        case "contact.updated":
          console.log(`[handleWebhookEvent] Contact updated: ${data.name}`);
          break;

        default:
          console.log(`[handleWebhookEvent] Unhandled event type: ${eventType}`);
      }
      console.log(`[handleWebhookEvent] ========== WEBHOOK EVENT COMPLETE ==========`);
    } catch (error) {
      console.error(`[handleWebhookEvent] ========== WEBHOOK EVENT ERROR ==========`);
      console.error(`[handleWebhookEvent] Error in handleWebhookEvent:`, error.message);
      console.error(`[handleWebhookEvent] Error stack:`, error.stack);
    }
  }

  /**
   * Handle matter created events
   * Fetches full matter details from Clio and sends tags to WiseTime
   */
  async function handleMatterCreatedEvent(webhookData) {
    try {
      const matterId = webhookData.id;
      console.log(`Fetching full matter details for matter ${matterId}...`);

      // Fetch full matter details from Clio
      const fullMatter = await clioService.fetchMatter(matterId);
      console.log(`Fetched matter: ${fullMatter.display_number} - ${fullMatter.description || "No description"}`);

      console.log(fullMatter);

      // Fetch client contact details if client exists (for phone, email, address keywords - Row 12, 13, 14)
      let clientContact = null;
      if (fullMatter.client?.id) {
        try {
          console.log(`Fetching client contact details for client ${fullMatter.client.id}...`);
          clientContact = await clioService.fetchContact(fullMatter.client.id);
          console.log(`Fetched client contact: ${clientContact.name}`);
        } catch (contactError) {
          console.error(`Failed to fetch client contact ${fullMatter.client.id}:`, contactError.message);
          // Continue without contact data - tags will still be created without contact keywords
        }
      }

      // Build WiseTime tags from matter data (with client contact info if available)
      const tags = clioService.buildWiseTimeTags(fullMatter, clientContact);
      console.log(`Built ${tags.length} matter tags for WiseTime`);

      // Fetch related contacts and build additional tags for name, phone, address, email
      try {
        console.log(`Fetching related contacts for matter ${matterId}...`);
        const relatedContacts = await clioService.fetchRelatedContacts(matterId);
        console.log(`Fetched ${relatedContacts.length} related contacts`);

        if (relatedContacts.length > 0) {
          const contactTags = clioService.buildRelatedContactTags(relatedContacts, matterId, fullMatter.display_number);
          tags.push(...contactTags);
          console.log(`Added ${contactTags.length} contact tags (total: ${tags.length})`);
        }
      } catch (relatedContactsError) {
        console.error(`Failed to fetch related contacts for matter ${matterId}:`, relatedContactsError.message);
        // Continue without related contacts - main tags will still be sent
      }

      // Send tags to WiseTime
      const result = await clioService.sendTagsToWiseTime(tags);
      console.log(`WiseTime response:`, result);

      console.log(`Successfully processed matter ${matterId} and sent ${tags.length} tags to WiseTime`);
    } catch (error) {
      console.error(`Error handling matter created event:`, error.message);
    }
  }

  /**
   * Handle document created/updated events
   * Fetches full document details, updates the name, and processes for tag extraction
   * If document fetch fails, falls back to treating the ID as a matter ID
   */
  async function handleDocumentEvent(action, webhookData) {
    const id = webhookData.id;
    console.log(`[handleDocumentEvent] Starting - Action: ${action}, Document ID: ${id}`);
    console.log(`[handleDocumentEvent] Webhook data:`, JSON.stringify(webhookData));

    try {
      console.log(`[handleDocumentEvent] Fetching document details for ID: ${id}`);
      const fullDocument = await clioService.fetchDocument(id);
      console.log(`[handleDocumentEvent] Document fetched successfully:`, JSON.stringify(fullDocument));

      // Check if document has a matter
      if (!fullDocument.matter || !fullDocument.matter.id) {
        console.log(`[handleDocumentEvent] Document has no associated matter - Skipping processing`);
        return;
      }

      const matterId = fullDocument.matter.id;
      const originalName = fullDocument.name;
      console.log(`[handleDocumentEvent] Matter ID: ${matterId}, Original name: ${originalName}`);

      // Step 2: Construct new name - ID at END per client feedback (Row 4)
      // Format: {original_document_name}_{matter.id} (preserving extension)
      // Example: Notice_of_Filing.pdf -> Notice_of_Filing_12345.pdf
      const lastDotIndex = originalName.lastIndexOf(".");
      let newName;
      if (lastDotIndex > 0) {
        const nameWithoutExt = originalName.substring(0, lastDotIndex);
        const ext = originalName.substring(lastDotIndex);
        newName = `${nameWithoutExt}_${matterId}${ext}`;
      } else {
        newName = `${originalName}_${matterId}`;
      }
      console.log(`[handleDocumentEvent] New name constructed: ${newName}`);

      // Check if name already has the matter ID suffix (avoid infinite loop)
      const suffixPattern = new RegExp(`_${matterId}(\\.\\w+)?$`);
      if (suffixPattern.test(originalName)) {
        console.log(`[handleDocumentEvent] Document name already has matter ID suffix - Skipping rename`);
        return;
      }

      // Step 3: Update document name
      console.log(`[handleDocumentEvent] Updating document name from "${originalName}" to "${newName}"`);
      await clioService.updateDocumentName(id, newName);
      console.log(`[handleDocumentEvent] Document name updated successfully`);

      // Step 4: Download and process the document for tag extraction (only for new documents)
      if (action === "created") {
        console.log(`[handleDocumentEvent] Action is "created" - Starting download and processing`);
        try {
          console.log(`[handleDocumentEvent] Calling downloadDocument for ID: ${id}`);
          const { buffer, filename, contentType } = await clioService.downloadDocument(id);
          console.log(`[handleDocumentEvent] Download complete - Filename: ${filename}, Size: ${buffer?.length || 0} bytes, Type: ${contentType}`);

          console.log(`[handleDocumentEvent] Calling processDocument with filename: ${filename}`);
          const processingResult = await clioService.processDocument(buffer, filename, contentType, matterId, id);
          console.log(`[handleDocumentEvent] Processing complete - Result:`, JSON.stringify(processingResult));

          console.log(`[handleDocumentEvent] Document processing complete:`, {
            filename: processingResult.filename,
            tags_extracted: processingResult.tags_extracted,
            wisetime_created: processingResult.wisetime?.created || 0
          });
        } catch (downloadError) {
          console.error(`[handleDocumentEvent] ERROR during download/process for document ${id}`);
          console.error(`[handleDocumentEvent] Error message:`, downloadError.message);
          console.error(`[handleDocumentEvent] Error stack:`, downloadError.stack);
          // Don't throw - the document name was already updated successfully
        }
      } else {
        console.log(`[handleDocumentEvent] Action is "${action}" (not "created") - Skipping download and processing`);
      }
    } catch (error) {
      // Document fetch failed - this might actually be a matter ID
      console.log(`[handleDocumentEvent] Document fetch failed for ID ${id}, trying as matter ID...`);
      console.error(`[handleDocumentEvent] Original error:`, error.message);
      try {
        await handleMatterCreatedEvent({ id });
      } catch (matterError) {
        console.error(`[handleDocumentEvent] Failed to handle as both document and matter.`);
        console.error(`[handleDocumentEvent] Document error: ${error.message}`);
        console.error(`[handleDocumentEvent] Matter error: ${matterError.message}`);
      }
    }
  }

  /**
   * Manual webhook registration endpoint
   * Use this to register webhooks if server was restarted
   */
  router.post("/webhooks/register", (req, res) => {
    const { webhook_id, secret } = req.body;

    if (!webhook_id || !secret) {
      return res.status(400).json({
        error: "webhook_id and secret are required"
      });
    }

    webhookService.setWebhookSecret(webhook_id, secret);

    res.status(200).json({
      message: "Webhook registered successfully",
      webhook_id: webhook_id,
      total_webhooks: webhookService.getWebhookSecretsCount()
    });
  });

  // OAuth callback - automatically exchange code for tokens
  router.get("/oauth/callback", async (req, res) => {
    const code = req.query.code;
    if (!code) {
      return res.status(200).json({ status: "ok" });
    }

    try {
      const tokenData = await handleCallback(code);
      res.status(200).json({
        message: "Authorization successful",
        expires_in: tokenData.expires_in
      });
    } catch (error) {
      res.status(400).json({
        error: "Token exchange failed",
        details: error.response?.data || error.message
      });
    }
  });

  // Health check endpoint
  router.get("/health/clio", (req, res) => {
    const tokens = loadTokens();
    res.status(200).json({
      status: "healthy",
      activeWebhooks: webhookService.getWebhookSecretsCount(),
      hasAccessToken: !!clioService.getAccessToken() || !!tokens?.access_token,
      timestamp: new Date().toISOString()
    });
  });

  // List active webhooks
  router.get("/webhooks/list", (req, res) => {
    const webhooks = webhookService.getAllWebhookIds().map((id) => ({
      webhook_id: id,
      verified: true
    }));

    res.status(200).json({
      count: webhooks.length,
      webhooks
    });
  });

  app.use("/v3/api/legal-ops-automation-engine", router);
};
