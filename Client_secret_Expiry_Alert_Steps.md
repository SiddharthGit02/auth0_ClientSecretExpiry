Client secret Expiry Alert Steps
######################################
1. Auth0 Console Setup

Created a Machine-to-Machine (M2M) Application in Auth0 to generate a Client ID and Client Secret.

Granted this M2M app the necessary permissions to communicate with the Auth0 Management API.
client access - `read:clients`

2. Slack Integration

Created a custom Slack App in your workspace.

Enabled Incoming Webhooks and generated a unique URL tied to a specific Slack channel.

3. Standard Application Testing

Wrote a local Python script using only built-in libraries (urllib, json) to authenticate with Auth0 and pull standard application clients.

Added a test `secret_expires_at` date to a standard app via the Auth0 dashboard.

Successfully triggered a Slack alert based on that metadata.

4. Security

Installed python-dotenv to rip hardcoded credentials out of the source code.

Moved the Auth0 Domain, Client ID, Secret, and Slack URL into a local .env file.

###########################################
To put in .env file

AUTH0_DOMAIN="dev-something.auth0.com"
AUTH0_CLIENT_ID="clientID"
AUTH0_CLIENT_SECRET="clientSecret"
SLACK_WEBHOOK_URL="https://hooks.slack.com/services/something"