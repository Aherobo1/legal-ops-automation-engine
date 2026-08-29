const fs = require("fs");
const path = require("path");

const ENV_JSON_PATH = path.join(__dirname, "..", "env.json");
const TOKENS_PATH = path.join(__dirname, "..", "tokens.json");

/**
 * Load environment configuration from env.json
 * @returns {Object} Environment configuration
 */
function loadEnvConfig() {
  try {
    if (fs.existsSync(ENV_JSON_PATH)) {
      const data = fs.readFileSync(ENV_JSON_PATH, "utf8");
      return JSON.parse(data);
    }
  } catch (error) {
    console.error("Error loading env.json:", error);
  }
  return {};
}

/**
 * Update environment configuration in env.json
 * @param {Object} updates - Key-value pairs to update
 */
function updateEnvConfig(updates) {
  try {
    const config = loadEnvConfig();
    const updatedConfig = { ...config, ...updates };
    fs.writeFileSync(ENV_JSON_PATH, JSON.stringify(updatedConfig, null, 2), "utf8");
    return updatedConfig;
  } catch (error) {
    console.error("Error updating env.json:", error);
    throw error;
  }
}

/**
 * Get a specific environment variable
 * @param {string} key - Environment variable key
 * @param {*} defaultValue - Default value if not found
 * @returns {*} Environment variable value
 */
function getEnv(key, defaultValue = undefined) {
  const config = loadEnvConfig();
  return config[key] !== undefined ? config[key] : defaultValue;
}

/**
 * Load OAuth tokens from tokens.json
 * @returns {Object|null} Token data or null
 */
function loadTokens() {
  try {
    if (fs.existsSync(TOKENS_PATH)) {
      const data = fs.readFileSync(TOKENS_PATH, "utf8");
      return JSON.parse(data);
    }
  } catch (error) {
    console.error("Error loading tokens.json:", error);
  }
  return null;
}

/**
 * Save OAuth tokens to tokens.json and update env.json
 * @param {Object} tokenData - Token data to save
 * @returns {Object} Saved token data
 */
function saveTokens(tokenData) {
  try {
    const tokens = {
      access_token: tokenData.access_token,
      refresh_token: tokenData.refresh_token,
      expires_in: tokenData.expires_in,
      token_type: tokenData.token_type,
      saved_at: new Date().toISOString()
    };

    // Save to tokens.json
    fs.writeFileSync(TOKENS_PATH, JSON.stringify(tokens, null, 2), "utf8");

    // Update env.json with new tokens
    updateEnvConfig({
      CLIO_ACCESS_TOKEN: tokenData.access_token,
      CLIO_REFRESH_TOKEN: tokenData.refresh_token
    });

    return tokens;
  } catch (error) {
    console.error("Error saving tokens:", error);
    throw error;
  }
}

/**
 * Get all environment variables as an object
 * @returns {Object} All environment variables
 */
function getAllEnv() {
  return loadEnvConfig();
}

module.exports = {
  loadEnvConfig,
  updateEnvConfig,
  getEnv,
  loadTokens,
  saveTokens,
  getAllEnv,
  ENV_JSON_PATH,
  TOKENS_PATH
};
