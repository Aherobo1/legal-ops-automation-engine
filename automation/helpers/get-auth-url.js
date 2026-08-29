const config = require("./config");

const CLIENT_ID = config.getEnv("CLIO_CLIENT_ID");
const REDIRECT_URI = config.getEnv("REDIRECT_URI", "https://fractionaltoronto.com/v3/api/legal-ops-automation-engine/oauth/callback");

const DEFAULT_SCOPES = [
  "webhooks:manage",
  "matters:read",
  "matters:write",
  "contacts:read",
  "contacts:write",
  "activities:read",
  "documents:read",
  "bills:read",
  "tasks:read",
  "calendar_entries:read",
  "time_entries:read"
];

function getAuthUrl(options = {}) {
  const { scopes, includeScopes = false } = options;

  const authUrl = new URL("https://app.clio.com/oauth/authorize");
  authUrl.searchParams.set("response_type", "code");
  authUrl.searchParams.set("client_id", CLIENT_ID);
  authUrl.searchParams.set("redirect_uri", REDIRECT_URI);

  if (includeScopes) {
    authUrl.searchParams.set("scope", (scopes || DEFAULT_SCOPES).join(" "));
  }

  return authUrl.toString();
}

module.exports = {
  getAuthUrl,
  CLIENT_ID,
  REDIRECT_URI,
  DEFAULT_SCOPES
};

// CLI execution
if (require.main === module) {
  console.log("\n📋 Required Scopes:");
  DEFAULT_SCOPES.forEach((scope) => console.log(`   - ${scope}`));

  console.log("\n🔗 Authorization URL (without scopes):");
  console.log(getAuthUrl());

  console.log("\n🔗 Authorization URL (with scopes):");
  console.log(getAuthUrl({ includeScopes: true }));
}
