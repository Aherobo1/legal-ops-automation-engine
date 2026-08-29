const clioWebhook = require("./clio-webhook");
const webhookManagement = require("./webhook-management");

module.exports = (app) => {
  [clioWebhook(app), webhookManagement(app)];
};
