const crypto = require("crypto");
const fs = require("fs");
const path = require("path");

// Path to JSON file for storing webhook secrets
const WEBHOOK_SECRETS_FILE = path.join(__dirname, "..", "webhook-secrets.json");

/**
 * Load webhook secrets from JSON file
 * @returns {Object} Object mapping webhook_id to secret
 */
function loadWebhookSecrets() {
  try {
    if (fs.existsSync(WEBHOOK_SECRETS_FILE)) {
      const data = fs.readFileSync(WEBHOOK_SECRETS_FILE, "utf8");
      return JSON.parse(data);
    }
  } catch (error) {
    console.error("Error loading webhook secrets:", error);
  }
  return {};
}

/**
 * Save webhook secrets to JSON file
 * @param {Object} secrets - Object mapping webhook_id to secret
 */
function saveWebhookSecrets(secrets) {
  try {
    fs.writeFileSync(WEBHOOK_SECRETS_FILE, JSON.stringify(secrets, null, 2), "utf8");
  } catch (error) {
    console.error("Error saving webhook secrets:", error);
  }
}

/**
 * Get a webhook secret by ID
 * @param {string} webhookId - The webhook ID
 * @returns {string|undefined} The secret or undefined if not found
 */
function getWebhookSecret(webhookId) {
  const secrets = loadWebhookSecrets();
  return secrets[String(webhookId)];
}

/**
 * Set a webhook secret
 * @param {string} webhookId - The webhook ID
 * @param {string} secret - The secret to store
 */
function setWebhookSecret(webhookId, secret) {
  const secrets = loadWebhookSecrets();
  secrets[String(webhookId)] = secret;
  saveWebhookSecrets(secrets);
}

/**
 * Get all webhook IDs
 * @returns {string[]} Array of webhook IDs
 */
function getAllWebhookIds() {
  const secrets = loadWebhookSecrets();
  return Object.keys(secrets);
}

/**
 * Get the count of webhook secrets
 * @returns {number} Number of stored webhook secrets
 */
function getWebhookSecretsCount() {
  const secrets = loadWebhookSecrets();
  return Object.keys(secrets).length;
}

/**
 * Verify HMAC-SHA256 signature from Clio
 */
function verifySignature(secret, body, signature) {
  const hmac = crypto.createHmac("sha256", secret);
  hmac.update(body);
  const computedSignature = hmac.digest("hex");

  return crypto.timingSafeEqual(Buffer.from(signature), Buffer.from(computedSignature));
}

module.exports = {
  loadWebhookSecrets,
  saveWebhookSecrets,
  getWebhookSecret,
  setWebhookSecret,
  getAllWebhookIds,
  getWebhookSecretsCount,
  verifySignature
};
