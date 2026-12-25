import os
import requests

BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
BOT_USERNAME = os.environ.get("BOT_USERNAME", "MelaApp_bot")
CHANNEL_ID = "@Melaapp1"
PHOTO_URL = "https://johnmoney09.github.io/melaapp/welcome.png"

bot_url = f"https://t.me/{BOT_USERNAME}?start=channel"

caption = (
    "Welcome to MelaApp 🎉\n"
    "Complete available tasks, track your rewards and manage withdrawals directly in Telegram.\n\n"
    "እንኳን ወደ MelaApp በደህና መጡ! 🎉\n"
    "ያሉትን ተግባራት ይስሩ፣ ሽልማቶችዎን ይከታተሉ እና የገንዘብ ማውጣት ጥያቄዎችን በTelegram ያስተዳድሩ።"
)

payload = {
    "chat_id": CHANNEL_ID,
    "photo": PHOTO_URL,
    "caption": caption,
    "reply_markup": {
        "inline_keyboard": [
            [{"text": "🚀 Open MelaApp", "url": bot_url}]
        ]
    },
}

r = requests.post(
    f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto",
    json=payload,
    timeout=15,
)
print(r.status_code, r.text)
