import os
import json
import urllib.request
from datetime import datetime, timezone
from dotenv import load_dotenv

# --- 1. Configuration ---
load_dotenv()

# os.getenv() will now automatically read from your .env file
AUTH0_DOMAIN = os.getenv("AUTH0_DOMAIN")
AUTH0_CLIENT_ID = os.getenv("AUTH0_CLIENT_ID")
AUTH0_CLIENT_SECRET = os.getenv("AUTH0_CLIENT_SECRET")
SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL")

ALERT_WINDOW_DAYS = 30

def get_auth0_token():
    """Fetches a Management API token from Auth0."""
    url = f"https://{AUTH0_DOMAIN}/oauth/token"
    payload = {
        "client_id": AUTH0_CLIENT_ID,
        "client_secret": AUTH0_CLIENT_SECRET,
        "audience": f"https://{AUTH0_DOMAIN}/api/v2/",
        "grant_type": "client_credentials"
    }
    
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    
    try:
        with urllib.request.urlopen(req) as response:
            response_data = json.loads(response.read().decode("utf-8"))
            return response_data.get("access_token")
    except Exception as e:
        print(f"❌ Failed to get Auth0 token: {e}")
        exit(1)

def get_auth0_clients(token):
    """Pulls the list of all clients (applications) in the Auth0 tenant."""
    url = f"https://{AUTH0_DOMAIN}/api/v2/clients"
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"})
    
    try:
        with urllib.request.urlopen(req) as response:
            return json.loads(response.read().decode("utf-8"))
    except Exception as e:
        print(f"❌ Failed to fetch clients: {e}")
        exit(1)

def send_slack_notification(app_name, days_left):
    """Fires a notification to Slack using the webhook URL."""
    message = {
        "text": f"⚠️ *Auth0 Alert:* The client secret for `{app_name}` expires in *{days_left} days* (Tomorrow)! Please rotate it."
    }
    
    data = json.dumps(message).encode("utf-8")
    req = urllib.request.Request(SLACK_WEBHOOK_URL, data=data, headers={"Content-Type": "application/json"})
    
    try:
        with urllib.request.urlopen(req) as response:
            print(f"✅ Slack notification successfully sent for {app_name}!")
    except Exception as e:
        print(f"❌ Failed to send Slack message: {e}")

def main():
    print("🚀 Starting Auth0 Client Secret Expiration Check...")
    
    # Step 1: Fetch Token
    print("🔑 Fetching Management API token...")
    token = get_auth0_token()
    
    # Step 2: Pull Clients
    print("📥 Pulling list of Auth0 clients...")
    clients = get_auth0_clients(token)
    
    # Step 3: Loop through clients and check expiration
    now = datetime.now(timezone.utc)
    
    print(f"🔍 Scanning {len(clients)} clients for secrets expiring within {ALERT_WINDOW_DAYS} days...")
    
    for client in clients:
        app_name = client.get("name", "Unknown App")

        print(f"   -> Checking app: {app_name}")

        # --- NEW DEBUG BLOCK ---
        if app_name == "testAppAuth0":
            print(f"      [RAW METADATA DUMP]: {client.get('client_metadata')}")
        # -----------------------
        
        # Depending on how you set up your test, the expiration date might be a top-level 
        # attribute or nested in custom client_metadata. This safely checks both.
        expires_at_raw = client.get("client_secret_expires_at") or client.get("secret_expires_at")
        if not expires_at_raw and "client_metadata" in client:
            expires_at_raw = client["client_metadata"].get("secret_expires_at")
            
        if not expires_at_raw:
            continue
            
        # Parse the date. This handles both Unix Timestamps (integers) and ISO strings.
        if isinstance(expires_at_raw, (int, float)):
            expires_date = datetime.fromtimestamp(expires_at_raw, tz=timezone.utc)
        else:
            # Clean up 'Z' timezone indicator if present for Python compatibility
            clean_date_str = str(expires_at_raw).replace("Z", "+00:00")
            expires_date = datetime.fromisoformat(clean_date_str)
            
        days_left = (expires_date - now).days
        
        # Step 4 & 5: Notice the expiration and fire notification
        if 0 <= days_left <= ALERT_WINDOW_DAYS:
            print(f"   🚨 MATCH: '{app_name}' expires in {days_left} days!")
            send_slack_notification(app_name, days_left)
        elif days_left < 0:
            print(f"   ⚠️ '{app_name}' is ALREADY expired ({-days_left} days ago).")
        else:
            print(f"   ✅ '{app_name}' is safe ({days_left} days left).")

    print("🏁 Script execution complete.")

if __name__ == "__main__":
    main()