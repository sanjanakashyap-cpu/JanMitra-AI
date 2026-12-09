"""Simulate exactly what process_whatsapp_message does: send via Twilio REST API."""
from dotenv import load_dotenv
from twilio.rest import Client
import os

load_dotenv()

client = Client(os.getenv("TWILIO_ACCOUNT_SID"), os.getenv("TWILIO_AUTH_TOKEN"))

try:
    message = client.messages.create(
        from_=os.getenv("TWILIO_WHATSAPP_NUMBER"),
        to="whatsapp:+919148551418",
        body="JanMitra AI test: this is the answer delivery path check."
    )
    print("SENT OK, SID:", message.sid, "| status:", message.status)
except Exception as e:
    print("FAILED:", repr(e))
    print("code:", getattr(e, "code", None))
    print("status:", getattr(e, "status", None))
    print("msg:", getattr(e, "msg", None))
    print("details:", getattr(e, "details", None))
