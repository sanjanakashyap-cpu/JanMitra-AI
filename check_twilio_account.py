"""Show account details for the credentials in .env."""
from dotenv import load_dotenv
from twilio.rest import Client
import os

load_dotenv()

sid = os.getenv("TWILIO_ACCOUNT_SID")
client = Client(sid, os.getenv("TWILIO_AUTH_TOKEN"))

acct = client.api.accounts(sid).fetch()
print("Account SID:", acct.sid)
print("Friendly name:", acct.friendly_name)
print("Status:", acct.status)
print("Date created:", acct.date_created)

# Also show the sandbox settings (join code + webhook URL)
try:
    s = client.preview.trusted_comms.branded_channels  # may not work on all accounts
except Exception:
    pass

try:
    sandboxes = client.api.v1.apps.list()  # not sandbox; skip
except Exception:
    pass

print("\nInbound phone numbers:")
for n in client.incoming_phone_numbers.list():
    print(" -", n.phone_number, "|", n.friendly_name)
