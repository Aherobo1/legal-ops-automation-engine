const webhookRoutes = require("./webhook_routes/index");

module.exports = function (app) {
  [webhookRoutes(app)];
};
