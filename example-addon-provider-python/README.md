# Example Add-on Provider (Python)

This is a simple example of a Clever Cloud Add-on Provider implemented in Python with Flask.
It demonstrates the two main components required for an add-on provider:
1.  **API Backend**: Handles provisioning and deprovisioning of resources.
2.  **Dashboard**: Handles SSO authentication and displays a user interface.

## Prerequisites

- Python 3.8 or higher
- `pip`
- [Clever Cloud CLI](https://www.clever-cloud.com/doc/reference/clever-tools/getting_started/) (`clever-tools`)

## Installation

It is highly recommended to use a virtual environment (`venv`) to manage dependencies.

1.  **Create a virtual environment**:
    ```bash
    python3 -m venv venv
    ```

2.  **Activate the virtual environment**:
    -   On macOS/Linux:
        ```bash
        source venv/bin/activate
        ```
    -   On Windows:
        ```bash
        .\venv\Scripts\activate
        ```

3.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## Configuration

You need to set the following environment variables. You can export them in your shell or use a `.env` file (if you add `python-dotenv`):

```bash
export ADDON_PROVIDER_ID="addon_provider_demo"
export ADDON_PROVIDER_PWD="your_secure_password"
export ADDON_PROVIDER_SALT="your_secure_salt"
```

These values must match what you put in your Add-on Manifest.

## Running

This example consists of a single script:

1.  **Server** (Runs on port 8080 by default):
    ```bash
    python3 server.py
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
    clever create --type python example-addon-provider-python
    ```

3.  **Configure Environment Variables**:
    Set the variables required by the application. You should generate secure random values for production.
    ```bash
    clever env set ADDON_PROVIDER_ID addon_provider_demo
    clever env set ADDON_PROVIDER_PWD your_secure_password
    clever env set ADDON_PROVIDER_SALT your_secure_salt
    clever env set CC_PYTHON_MODULE server:app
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

### Dashboard (SSO)

The dashboard expects a POST request with `id`, `token`, and `timestamp`. The token is a SHA1 hash of `id:SALT:timestamp`.
