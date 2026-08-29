const clioService = require("../services/clio.service");

/**
 * Create a new webhook
 * @param {Object} config - Webhook configuration
 * @returns {Promise<Object>} Created webhook data
 */
async function createWebhook(config) {
  return await clioService.createWebhook(config);
}

/**
 * Get a single webhook by ID
 * @param {string} webhookId - Webhook ID
 * @returns {Promise<Object>} Webhook data
 */
async function getWebhook(webhookId) {
  return await clioService.getWebhook(webhookId);
}

/**
 * List all webhooks (basic list)
 * @returns {Promise<Array>} List of webhooks
 */
async function listWebhooks() {
  return await clioService.listWebhooks();
}

/**
 * List all webhooks with full details (fetches each individually)
 * This is slower but includes all fields like shared_secret
 * @returns {Promise<Array>} List of webhooks with full details
 */
async function listWebhooksDetailed() {
  return await clioService.listWebhooksDetailed();
}

/**
 * Update a webhook
 * @param {string} webhookId - Webhook ID
 * @param {Object} updates - Updates to apply
 * @returns {Promise<Object>} Updated webhook data
 */
async function updateWebhook(webhookId, updates) {
  return await clioService.updateWebhook(webhookId, updates);
}

/**
 * Delete a webhook
 * @param {string} webhookId - Webhook ID
 */
async function deleteWebhook(webhookId) {
  return await clioService.deleteWebhook(webhookId);
}

/**
 * Extend webhook expiry
 * @param {string} webhookId - Webhook ID
 * @param {number} days - Number of days to extend
 * @returns {Promise<Object>} Updated webhook data
 */
async function extendWebhookExpiry(webhookId, days = 30) {
  return await clioService.extendWebhookExpiry(webhookId, days);
}

/**
 * Activate a webhook
 * Automatically fetches the webhook to get shared_secret
 * @param {string} webhookId - Webhook ID
 * @returns {Promise<Object>} Activated webhook data
 */
async function activateWebhook(webhookId) {
  return await clioService.activateWebhook(webhookId);
}

module.exports = {
  createWebhook,
  getWebhook,
  listWebhooks,
  listWebhooksDetailed,
  updateWebhook,
  deleteWebhook,
  extendWebhookExpiry,
  activateWebhook
};
