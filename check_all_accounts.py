"""List all accounts (incl. subaccounts) and their recent messages."""
from dotenv import load_dotenv
from twilio.rest import Client
import os

load_dotenv()

client = Client(os.getenv("TWILIO_ACCOUNT_SID"), os.getenv("TWILIO_AUTH_TOKEN"))

accounts = client.api.accounts.list(limit=20)
print("Accounts:")
for a in accounts:
    print(f" - {a.sid} | {a.friendly_name} | {a.status} | created {a.date_created}")

print()
for a in accounts:
    if a.status != "active":
        continue
    sub = Client(a.sid, os.getenv("TWILIO_AUTH_TOKEN"))
    try:
        msgs = sub.messages.list(limit=50)
    except Exception as e:
        print(f"[{a.friendly_name}] cannot list messages: {e}")
        continue
    print(f"[{a.friendly_name}] {len(msgs)} recent messages")
    for m in sorted(msgs, key=lambda x: x.date_created or 0):
        print(f"  {m.date_created} | {m.direction} | {m.status} | to={m.to} | from={m.from_} | "
              f"err={m.error_code} {m.error_message} | {m.body[:60]!r}")
