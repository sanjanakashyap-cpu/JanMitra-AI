import os
import requests
from dotenv import load_dotenv

load_dotenv()

SID = os.getenv("TWILIO_ACCOUNT_SID")
TOKEN = os.getenv("TWILIO_AUTH_TOKEN")

r = requests.post(
    f"https://api.twilio.com/2010-04-01/Accounts/{SID}/Messages.json",
    auth=(SID, TOKEN),
    data={
        "From": "whatsapp:+14155238886",
        "To": "whatsapp:+919148551418",
        "Body": "JanMitra AI raw test",
    },
)

print(r.status_code)
print(r.text)