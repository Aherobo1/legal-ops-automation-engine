const axios = require("axios");
const config = require("./config");

const CLIENT_ID = config.getEnv("CLIO_CLIENT_ID", "BLxk6INQJTI0td9oiEhrpuFnXfAKyBegTcBDV6sf");
const CLIENT_SECRET = config.getEnv("CLIO_CLIENT_SECRET", "OxNxA3zpj966PCQm3Bd0nfM3TsPy61XScUspJT3e");
const REDIRECT_URI = config.getEnv("REDIRECT_URI", "https://2076-2a01-4b00-d042-c200-6c1c-211-2212-df4d.ngrok-free.app/");

async function exchangeCodeForToken(authorizationCode) {
  const params = new URLSearchParams();
  params.append("client_id", CLIENT_ID);
  params.append("client_secret", CLIENT_SECRET);
  params.append("grant_type", "authorization_code");
  params.append("code", authorizationCode);
  params.append("redirect_uri", REDIRECT_URI);

  const response = await axios.post("https://app.clio.com/oauth/token", params, {
    headers: { "Content-Type": "application/x-www-form-urlencoded" }
  });

  return response.data;
}

function saveTokens(tokenData) {
  return config.saveTokens(tokenData);
}

function loadTokens() {
  return config.loadTokens();
}

async function handleCallback(authorizationCode) {
  const tokenData = await exchangeCodeForToken(authorizationCode);
  saveTokens(tokenData);
  return tokenData;
}

module.exports = {
  exchangeCodeForToken,
  handleCallback,
  saveTokens,
  loadTokens,
  CLIENT_ID,
  REDIRECT_URI
};

// CLI execution
if (require.main === module) {
  const code = process.argv[2];

  if (!code) {
    console.error("\n❌ Error: Authorization code is required\n");
    console.log("Usage: node oauth-exchange.js <authorization_code>\n");
    console.log("Example:");
    console.log("  node oauth-exchange.js abc123xyz789\n");
    console.log("Get the authorization code by:");
    console.log("  1. Run: node get-auth-url.js");
    console.log("  2. Visit the URL in your browser");
    console.log("  3. After authorizing, copy the 'code' parameter from the redirect URL\n");
    process.exit(1);
  }

  console.log("\n🔄 Exchanging authorization code for access tokens...\n");

  handleCallback(code)
    .then((tokenData) => {
      console.log("✅ Success! Tokens saved to tokens.json and env.json\n");
      console.log("Token Details:");
      console.log("  Access Token:", tokenData.access_token.substring(0, 20) + "...");
      console.log("  Refresh Token:", tokenData.refresh_token ? tokenData.refresh_token.substring(0, 20) + "..." : "N/A");
      console.log("  Expires In:", tokenData.expires_in, "seconds");
      console.log("  Token Type:", tokenData.token_type);
      console.log("\n✨ You're all set! The tokens have been saved and are ready to use.\n");
    })
    .catch((error) => {
      console.error("\n❌ Error exchanging code for token:\n");
      if (error.response?.data) {
        console.error("API Error:", JSON.stringify(error.response.data, null, 2));
      } else {
        console.error(error.message);
      }
      console.log("\nTips:");
      console.log("  - Make sure the authorization code is correct");
      console.log("  - Authorization codes expire quickly (use within a few minutes)");
      console.log("  - Check that CLIENT_ID and CLIENT_SECRET are correct in env.json\n");
      process.exit(1);
    });
}
