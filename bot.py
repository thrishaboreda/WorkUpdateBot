import os
import requests

BOT_TOKEN = os.getenv("7985129040:AAHTzfK77JNCB9E9qr7KXiMXozoeAniNSTQ")
CHAT_ID = os.getenv("2070888445")

if not BOT_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN secret is missing.")

if not CHAT_ID:
    raise ValueError("TELEGRAM_CHAT_ID secret is missing.")

message = "⏰ Reminder: Please send your 1-hour work update to Sir."

url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

response = requests.post(
    url,
    data={
        "chat_id": CHAT_ID,
        "text": message,
    },
    timeout=30,
)

response.raise_for_status()

print("Telegram reminder sent successfully.")