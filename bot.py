import requests
import schedule
import time
import os

BOT_TOKEN = os.getenv("7985129040:AAHTzfK77JNCB9E9qr7KXiMXozoeAniNSTQ")
CHAT_ID = os.getenv("2070888445")

def reminder():
    message = "⏰ Reminder: Please send your 1-hour work update to Sir."
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    requests.post(
        url,
        data={
            "chat_id": 2070888445,
            "text": message
        }
    )

print("Bot started...")

schedule.every().hour.do(reminder)

while True:
    schedule.run_pending()
    time.sleep(1)