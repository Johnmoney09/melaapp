import os
import requests

BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()
BOT_USERNAME = os.environ.get("BOT_USERNAME", "MelaApp_bot").strip()
CHANNEL_ID = os.environ.get("CHANNEL_ID", "@Melaapp1").strip()
PHOTO_URL = "https://johnmoney09.github.io/melaapp/welcome.png"

bot_url = f"https://t.me/{BOT_USERNAME}?start=channel"

caption = (
    "Welcome to MelaApp 🎉\n"
    "Complete available tasks, track your rewards and manage withdrawals directly in Telegram.\n\n"
    "እንኳን ወደ MelaApp በደህና መጡ! 🎉\n"
    "ያሉትን ተግባራት ይስሩ፣ ሽልማቶችዎን ይከታተሉ እና የገንዘብ ማውጣት ጥያቄዎችን በTelegram ያስተዳድሩ።"
)

# 1) ፎቶ URL በbrowser/server ይገኛል ወይ?
img_check = requests.head(PHOTO_URL, timeout=10)
print("PHOTO_CHECK:", img_check.status_code)

# 2) በመጀመሪያ sendPhoto ሞክር
r = requests.post(
    f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto",
    json={
        "chat_id": CHANNEL_ID,
        "photo": PHOTO_URL,
        "caption": caption,
        "reply_markup": {
            "inline_keyboard": [
                [{"text": "🚀 Open MelaApp", "url": bot_url}]
            ]
        },
    },
    timeout=15,
)
print("SEND_PHOTO:", r.status_code, r.text)

# 3) sendPhoto ካልተሳካ በsendMessage ሞክር (ችግሩ ፎቶ ብቻ መሆኑን ለማረጋገጥ)
if not r.ok:
    r2 = requests.post(
        f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
        json={
            "chat_id": CHANNEL_ID,
            "text": caption,
            "reply_markup": {
                "inline_keyboard": [
                    [{"text": "🚀 Open MelaApp", "url": bot_url}]
                ]
            },
        },
        timeout=15,
    )
    print("SEND_MSG:", r2.status_code, r2.text)
