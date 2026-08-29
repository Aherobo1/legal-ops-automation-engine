const axios = require("axios");
const config = require("./config");

const CLIENT_ID = config.getEnv("CLIO_CLIENT_ID", "BLxk6INQJTI0td9oiEhrpuFnXfAKyBegTcBDV6sf");
const CLIENT_SECRET = config.getEnv("CLIO_CLIENT_SECRET", "OxNxA3zpj966PCQm3Bd0nfM3TsPy61XScUspJT3e");

async function refreshAccessToken(refreshToken) {
  const params = new URLSearchParams();
  params.append("client_id", CLIENT_ID);
  params.append("client_secret", CLIENT_SECRET);
  params.append("grant_type", "refresh_token");
  params.append("refresh_token", refreshToken);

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

async function refreshAndSave(refreshToken) {
  const token = refreshToken || loadTokens()?.refresh_token || config.getEnv("CLIO_REFRESH_TOKEN");
  if (!token) throw new Error("No refresh token available");

  const tokenData = await refreshAccessToken(token);
  saveTokens(tokenData);
  return tokenData;
}

module.exports = {
  refreshAccessToken,
  refreshAndSave,
  saveTokens,
  loadTokens
};

// CLI execution
if (require.main === module) {
  console.log("\n🔄 Refreshing access token...\n");

  refreshAndSave()
    .then((tokenData) => {
      console.log("✅ Success! Tokens refreshed and saved\n");
      console.log("New Token Details:");
      console.log("  Access Token:", tokenData.access_token.substring(0, 20) + "...");
      console.log("  Refresh Token:", tokenData.refresh_token ? tokenData.refresh_token.substring(0, 20) + "..." : "N/A");
      console.log("  Expires In:", tokenData.expires_in, "seconds");
      console.log("  Token Type:", tokenData.token_type);
      console.log("\n✨ Tokens have been updated in tokens.json and env.json\n");
    })
    .catch((error) => {
      console.error("\n❌ Error refreshing token:\n");
      if (error.response?.data) {
        console.error("API Error:", JSON.stringify(error.response.data, null, 2));
      } else {
        console.error(error.message);
      }
      console.log("\nTips:");
      console.log("  - Make sure you have a valid refresh token in env.json or tokens.json");
      console.log("  - Check that CLIENT_ID and CLIENT_SECRET are correct");
      console.log("  - If refresh token is expired, run the full OAuth flow again\n");
      process.exit(1);
    });
}
