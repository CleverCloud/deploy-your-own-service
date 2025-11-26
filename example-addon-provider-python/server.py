import os
import logging
from hashlib import sha1
from flask import Flask, request, jsonify, make_response
from flask_httpauth import HTTPBasicAuth, HTTPTokenAuth
from werkzeug.security import generate_password_hash, check_password_hash

# --- Configuration ---
ADDON_PROVIDER_ID = os.getenv("ADDON_PROVIDER_ID")
ADDON_PROVIDER_PWD = os.getenv("ADDON_PROVIDER_PWD")
ADDON_PROVIDER_SALT = os.getenv("ADDON_PROVIDER_SALT")

required_env = [ADDON_PROVIDER_ID, ADDON_PROVIDER_PWD, ADDON_PROVIDER_SALT]
if None in required_env:
    raise Exception('Missing Env Variable : {}'.format(' and '.join([v for v in required_env if v is None])))

# --- App Setup ---
app = Flask(__name__)
logging.basicConfig(level=logging.DEBUG)

# --- Authentication ---
auth_basic = HTTPBasicAuth()
auth_token = HTTPTokenAuth(scheme='Bearer')

addon_ids = {
    ADDON_PROVIDER_ID: generate_password_hash(ADDON_PROVIDER_PWD)
}

@auth_basic.verify_password
def verify_password(addon_id, password):
    if addon_id in addon_ids and check_password_hash(addon_ids.get(addon_id), password):
        return addon_id

@auth_token.verify_token
def verify_token(arg):
    needed_arg = ['id', 'token', 'timestamp']
    for v in needed_arg:
        if v not in request.form:
            return False
    form_id = request.form['id']
    form_token = request.form['token']
    form_timestamp = request.form['timestamp']

    token = ':'.join([form_id, ADDON_PROVIDER_SALT, form_timestamp]).encode('utf-8')
    computed_token = sha1(token).hexdigest()

    return computed_token == form_token

# --- Routes ---

# API: Provisioning
@app.route('/addon_management', methods=['POST'])
@auth_basic.login_required
def addon_provisioning():
    logging.debug('Provisioning')
    data = request.json
    addon_id = data.get("addon_id")
    owner_id = data.get("owner_id")
    
    logging.info(f"Provisioning add-on {addon_id} for owner {owner_id}")

    # MOCK: In a real provider, you would create resources here.
    # We just return a success response with a dummy config variable.
    
    response = {
        "id": addon_id, # Using the requested ID as the resource ID for simplicity
        "config": {
            "EXAMPLE_ADDON_PROVIDER_PYTHON_9385_KEY": "Hello from Python"
        },
        "message": "Python Add-on Provisioned Successfully (Mock)"
    }

    return make_response(jsonify(response), 200)

# API: Deprovisioning
@app.route('/addon_management/<addon_id>', methods=['DELETE'])
@auth_basic.login_required
def delete_addon(addon_id):
    logging.debug(f"Deprovisioning add-on: {addon_id}")
    
    # MOCK: In a real provider, you would delete resources here.
    
    return make_response('success', 200)

# Dashboard: SSO Login & View
@app.route('/', methods=['POST'])
@auth_token.login_required
def dashboard():
    email = request.form.get('email', 'Unknown User')
    return f"""
    <html>
      <head>
        <title>Python Add-on Dashboard</title>
        <style>
          body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; padding: 2rem; line-height: 1.5; }}
          .container {{ max-width: 600px; margin: 0 auto; border: 1px solid #eaeaea; padding: 2rem; border-radius: 8px; }}
          h1 {{ color: #333; }}
          .success {{ color: green; font-weight: bold; }}
        </style>
      </head>
      <body>
        <div class="container">
          <h1>Python Add-on Dashboard</h1>
          <p class="success">✓ Authenticated successfully via SSO</p>
          <p>Welcome to your add-on dashboard.</p>
          <p>User: <strong>{email}</strong></p>
        </div>
      </body>
    </html>
    """

# --- Main ---
if __name__ == '__main__':
    port = int(os.getenv("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
