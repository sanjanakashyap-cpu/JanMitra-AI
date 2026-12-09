"""List WhatsApp content templates available on this Twilio account."""
from dotenv import load_dotenv
from twilio.rest import Client
import os

load_dotenv()

client = Client(os.getenv("TWILIO_ACCOUNT_SID"), os.getenv("TWILIO_AUTH_TOKEN"))

try:
    templates = client.content.v1.contents.list(limit=50)
    print(f"{len(templates)} content templates found:")
    for t in templates:
        print(f" - SID: {t.sid}")
        print(f"   name: {t.friendly_name}")
        print(f"   language: {t.language}")
        print(f"   types: {list(t.types.keys()) if t.types else None}")
        print()
except Exception as e:
    print("FAILED:", repr(e))
    print("code:", getattr(e, "code", None))
    print("msg:", getattr(e, "msg", None))
