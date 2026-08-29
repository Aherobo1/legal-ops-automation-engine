const express = require("express");
const webhookManager = require("../helpers/webhook-manager");

module.exports = (app) => {
  const router = express.Router();

  /**
   * Create a new webhook
  * POST /v3/api/legal-ops-automation-engine/webhooks/create
   * Body: { url, events, expires_at, model, fields }
   */
  router.post("/create", async (req, res) => {
    try {
      const config = req.body;

      if (!config.url) {
        return res.status(400).json({
          error: "Webhook URL is required",
          example: {
            url: "https://your-domain.com/webhook/clio",
            events: ["created", "updated"],
            model: "Document",
            expires_at: "2026-12-31T23:59:59Z"
          }
        });
      }

      const webhook = await webhookManager.createWebhook(config);

      res.status(201).json({
        success: true,
        message: "Webhook created successfully",
        data: webhook
      });
    } catch (error) {
      console.error("Error creating webhook:", error);
      res.status(500).json({
        error: "Failed to create webhook",
        details: error.response?.data || error.message
      });
    }
  });

  /**
   * List all webhooks
  * GET /v3/api/legal-ops-automation-engine/webhooks/all
   * Query params: ?detailed=true to fetch full details for each webhook
   */
  router.get("/all", async (req, res) => {
    try {
      const { detailed } = req.query;

      let webhooks;
      if (detailed === "true") {
        // Fetch each webhook individually for full details
        webhooks = await webhookManager.listWebhooksDetailed();
      } else {
        // Fast list with basic info
        webhooks = await webhookManager.listWebhooks();
      }

      res.status(200).json({
        success: true,
        count: webhooks.length,
        detailed: detailed === "true",
        data: webhooks
      });
    } catch (error) {
      console.error("Error listing webhooks:", error);
      res.status(500).json({
        error: "Failed to list webhooks",
        details: error.response?.data || error.message
      });
    }
  });

  /**
   * Get a single webhook by ID
  * GET /v3/api/legal-ops-automation-engine/webhooks/:webhookId
   */
  router.get("/:webhookId", async (req, res) => {
    try {
      const { webhookId } = req.params;
      const webhook = await webhookManager.getWebhook(webhookId);

      res.status(200).json({
        success: true,
        data: webhook
      });
    } catch (error) {
      console.error("Error fetching webhook:", error);
      res.status(500).json({
        error: "Failed to fetch webhook",
        details: error.response?.data || error.message
      });
    }
  });

  /**
   * Update a webhook
  * PATCH /v3/api/legal-ops-automation-engine/webhooks/:webhookId
   * Body: { url, events, expires_at, etc. }
   */
  router.patch("/:webhookId", async (req, res) => {
    try {
      const { webhookId } = req.params;
      const updates = req.body;

      if (Object.keys(updates).length === 0) {
        return res.status(400).json({
          error: "No updates provided",
          example: {
            url: "https://new-domain.com/webhook/clio",
            events: ["created", "updated", "deleted"],
            expires_at: "2026-12-31T23:59:59Z"
          }
        });
      }

      const webhook = await webhookManager.updateWebhook(webhookId, updates);

      res.status(200).json({
        success: true,
        message: "Webhook updated successfully",
        data: webhook
      });
    } catch (error) {
      console.error("Error updating webhook:", error);
      res.status(500).json({
        error: "Failed to update webhook",
        details: error.response?.data || error.message
      });
    }
  });

  /**
   * Delete a webhook
  * DELETE /v3/api/legal-ops-automation-engine/webhooks/:webhookId
   */
  router.delete("/:webhookId", async (req, res) => {
    try {
      const { webhookId } = req.params;

      await webhookManager.deleteWebhook(webhookId);

      res.status(200).json({
        success: true,
        message: "Webhook deleted successfully",
        webhook_id: webhookId
      });
    } catch (error) {
      console.error("Error deleting webhook:", error);
      res.status(500).json({
        error: "Failed to delete webhook",
        details: error.response?.data || error.message
      });
    }
  });

  /**
   * Extend webhook expiry
  * POST /v3/api/legal-ops-automation-engine/webhooks/:webhookId/extend
   * Body: { days: 30 } (optional, defaults to 30)
   */
  router.post("/:webhookId/extend", async (req, res) => {
    try {
      const { webhookId } = req.params;
      const { days = 30 } = req.body;

      if (days <= 0 || days > 365) {
        return res.status(400).json({
          error: "Days must be between 1 and 365"
        });
      }

      const webhook = await webhookManager.extendWebhookExpiry(webhookId, days);

      res.status(200).json({
        success: true,
        message: `Webhook expiry extended by ${days} days`,
        data: webhook
      });
    } catch (error) {
      console.error("Error extending webhook expiry:", error);
      res.status(500).json({
        error: "Failed to extend webhook expiry",
        details: error.response?.data || error.message
      });
    }
  });

  /**
   * Activate a webhook
  * POST /v3/api/legal-ops-automation-engine/webhooks/:webhookId/activate
   * Automatically fetches webhook to get shared_secret and activates it
   */
  router.post("/:webhookId/activate", async (req, res) => {
    try {
      const { webhookId } = req.params;

      const webhook = await webhookManager.activateWebhook(webhookId);

      res.status(200).json({
        success: true,
        message: "Webhook activated successfully",
        data: webhook
      });
    } catch (error) {
      console.error("Error activating webhook:", error);
      res.status(500).json({
        error: "Failed to activate webhook",
        details: error.response?.data || error.message
      });
    }
  });

  /**
   * Bulk create webhooks for multiple events
  * POST /v3/api/legal-ops-automation-engine/webhooks/bulk-create
   * Body: {
   *   url: "https://...",
   *   models: [
   *     { model: "Document", events: ["created", "updated"] },
   *     { model: "Matter", events: ["created", "updated"] }
   *   ]
   * }
   */
  router.post("/bulk-create", async (req, res) => {
    try {
      const { url, models, expires_at } = req.body;

      if (!url || !models || !Array.isArray(models)) {
        return res.status(400).json({
          error: "Invalid request format",
          example: {
            url: "https://your-domain.com/webhook/clio",
            expires_at: "2026-12-31T23:59:59Z",
            models: [
              { model: "Document", events: ["created", "updated"] },
              { model: "Matter", events: ["created", "updated"] }
            ]
          }
        });
      }

      const results = [];
      const errors = [];

      for (const modelConfig of models) {
        try {
          const webhook = await webhookManager.createWebhook({
            url,
            model: modelConfig.model,
            events: modelConfig.events,
            expires_at: expires_at || new Date(Date.now() + 30 * 24 * 60 * 60 * 1000).toISOString()
          });
          results.push({
            model: modelConfig.model,
            webhook_id: webhook.id,
            success: true
          });
        } catch (error) {
          errors.push({
            model: modelConfig.model,
            error: error.message
          });
        }
      }

      res.status(200).json({
        success: errors.length === 0,
        message: `Created ${results.length} webhooks, ${errors.length} failed`,
        created: results,
        failed: errors
      });
    } catch (error) {
      console.error("Error bulk creating webhooks:", error);
      res.status(500).json({
        error: "Failed to bulk create webhooks",
        details: error.message
      });
    }
  });

  app.use("/v3/api/legal-ops-automation-engine/webhooks", router);
};
