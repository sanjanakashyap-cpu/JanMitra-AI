"""Fetch recent Twilio WhatsApp messages to see delivery status / errors."""
from dotenv import load_dotenv
from twilio.rest import Client
import os

load_dotenv()

client = Client(os.getenv("TWILIO_ACCOUNT_SID"), os.getenv("TWILIO_AUTH_TOKEN"))

messages = client.messages.list(limit=15)

for m in reversed(messages):
    print(f"{m.date_created} | dir={m.direction} | status={m.status} | "
          f"to={m.to} | from={m.from_}")
    if m.error_code or m.error_message:
        print(f"    ERROR {m.error_code}: {m.error_message}")
    print(f"    body: {m.body[:80]!r}")
