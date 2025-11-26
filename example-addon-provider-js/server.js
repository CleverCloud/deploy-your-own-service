require('dotenv').config();
const express = require('express');
const auth = require('basic-auth');
const crypto = require('crypto');

const app = express();
const port = process.env.PORT || 8080;

// Middleware to parse JSON and URL-encoded bodies
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

// Environment variables
const ADDON_PROVIDER_ID = process.env.ADDON_PROVIDER_ID;
const ADDON_PROVIDER_PWD = process.env.ADDON_PROVIDER_PWD;
const ADDON_PROVIDER_SALT = process.env.ADDON_PROVIDER_SALT;

if (!ADDON_PROVIDER_ID || !ADDON_PROVIDER_PWD || !ADDON_PROVIDER_SALT) {
    console.error('Missing required environment variables: ADDON_PROVIDER_ID, ADDON_PROVIDER_PWD, ADDON_PROVIDER_SALT');
    process.exit(1);
}

// Basic Auth Middleware for API
const basicAuthMiddleware = (req, res, next) => {
    const user = auth(req);

    if (!user || user.name !== ADDON_PROVIDER_ID || user.pass !== ADDON_PROVIDER_PWD) {
        res.set('WWW-Authenticate', 'Basic realm="Add-on Provider"');
        return res.status(401).send('Authentication required.');
    }
    next();
};

// SSO Token Verification Middleware for Dashboard
const ssoAuthMiddleware = (req, res, next) => {
    const { id, token, timestamp } = req.body;

    if (!id || !token || !timestamp) {
        return res.status(403).send('Missing authentication fields.');
    }

    // Token computation: SHA1(id:SALT:timestamp)
    const data = `${id}:${ADDON_PROVIDER_SALT}:${timestamp}`;
    const computedToken = crypto.createHash('sha1').update(data).digest('hex');

    if (computedToken !== token) {
        return res.status(403).send('Invalid token.');
    }

    next();
};

// --- Routes ---

// API: Provisioning
app.post('/addon_management', basicAuthMiddleware, (req, res) => {
    const { addon_id, owner_id } = req.body;
    console.log(`Provisioning add-on for owner: ${owner_id}, addon_id: ${addon_id}`);

    // In a real provider, you would create a resource here (e.g., database, API key, etc.)
    // For this example, we mock a resource ID.
    const resourceId = crypto.randomUUID();

    res.status(200).json({
        id: resourceId,
        config: {
            "EXAMPLE_ADDON_PROVIDER_JS_8688_KEY": "Hello from Node.js"
        },
        message: "JS Add-on Provisioned Successfully"
    });
});

// API: Deprovisioning
app.delete('/addon_management/:addon_id', basicAuthMiddleware, (req, res) => {
    const { addon_id } = req.params;
    console.log(`Deprovisioning add-on: ${addon_id}`);

    // In a real provider, you would delete the resource associated with this ID.
    res.status(200).send('Add-on deprovisioned');
});

// Dashboard: SSO Login & View
app.post('/', ssoAuthMiddleware, (req, res) => {
    const { email } = req.body;
    res.send(`
    <html>
      <head>
        <title>JS Add-on Dashboard</title>
        <style>
          body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; padding: 2rem; line-height: 1.5; }
          .container { max-width: 600px; margin: 0 auto; border: 1px solid #eaeaea; padding: 2rem; border-radius: 8px; }
          h1 { color: #333; }
          .success { color: green; font-weight: bold; }
        </style>
      </head>
      <body>
        <div class="container">
          <h1>JS Add-on Dashboard</h1>
          <p class="success">✓ Authenticated successfully via SSO</p>
          <p>Welcome to your add-on dashboard.</p>
          ${email ? `<p>User: <strong>${email}</strong></p>` : ''}
        </div>
      </body>
    </html>
  `);
});

// Start server
app.listen(port, () => {
    console.log(`Add-on provider listening on port ${port}`);
});
