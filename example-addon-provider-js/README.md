# Example Add-on Provider (Node.js)

This is a simple example of a Clever Cloud Add-on Provider implemented in Node.js with Express.
It demonstrates the two main components required for an add-on provider:
1.  **API Backend**: Handles provisioning and deprovisioning of resources.
2.  **Dashboard**: Handles SSO authentication and displays a user interface.

## Prerequisites

- Node.js (v14+)
- npm
- [Clever Cloud CLI](https://www.clever-cloud.com/doc/reference/clever-tools/getting_started/) (`clever-tools`)

## Installation

```bash
npm install
```

## Configuration

You need to set the following environment variables. You can create a `.env` file in this directory:

```env
ADDON_PROVIDER_ID=addon_provider_demo
ADDON_PROVIDER_PWD=your_secure_password
ADDON_PROVIDER_SALT=your_secure_salt
PORT=8080
```

These values must match what you put in your Add-on Manifest.

## Running Locally

```bash
npm start
```

## Deploy in Clever Cloud

You can deploy this application on Clever Cloud using the CLI.

0.  **Initialize the repository**:
    ```bash
    git init
    git add .
    git commit -m "Initial commit"
    ```

1.  **Login** (if not already done):
    ```bash
    clever login
    ```

2.  **Create the application**:
    ```bash
    clever create --type node example-addon-provider-js
    ```

3.  **Configure Environment Variables**:
    Set the variables required by the application. You should generate secure random values for production.
    ```bash
    clever env set ADDON_PROVIDER_ID addon_provider_demo
    clever env set ADDON_PROVIDER_PWD your_secure_password
    clever env set ADDON_PROVIDER_SALT your_secure_salt
    ```
    *Note: `PORT` is automatically set by Clever Cloud.*

4.  **Deploy**:
    ```bash
    clever deploy
    ```

5.  **Get the Domain**:
    Once deployed, you can get your application URL:
    ```bash
    clever domain
    ```
    Use this domain to configure your **Add-on Manifest**:
    -   **Base URL**: `https://<your-app-domain>/addon_management`
    -   **SSO URL**: `https://<your-app-domain>/`

## Testing

### Provisioning (API)

```bash
curl -X POST http://localhost:8080/addon_management \
  -u "addon_provider_demo:your_secure_password" \
  -H "Content-Type: application/json" \
  -d '{"addon_id": "test-addon-1", "owner_id": "user-1"}'
```

### Deprovisioning (API)

```bash
curl -X DELETE http://localhost:8080/addon_management/test-addon-1 \
  -u "addon_provider_demo:your_secure_password"
```

### Dashboard (SSO)

The dashboard expects a POST request with `id`, `token`, and `timestamp`. The token is a SHA1 hash of `id:SALT:timestamp`.
