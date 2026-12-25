import os
import requests

BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()
BOT_USERNAME = os.environ.get("BOT_USERNAME", "MelaApp_bot").strip().lstrip("@")
MINIAPP_SHORT_NAME = os.environ.get("MINIAPP_SHORT_NAME", "app").strip().strip("/")
CHANNEL_ID = os.environ.get("CHANNEL_ID", "@Melaapp1").strip()
PHOTO_URL = "https://johnmoney09.github.io/melaapp/welcome.png"
WEBAPP_URL = "https://johnmoney09.github.io/melaapp/"

CAPTION = (
    "Welcome to MelaApp 🎉\n"
    "Complete available tasks, track your rewards and manage withdrawals directly in Telegram.\n\n"
    "እንኳን ወደ MelaApp በደህና መጡ! 🎉\n"
    "ያሉትን ተግባራት ይስሩ፣ ሽልማቶችዎን ይከታተሉ እና የገንዘብ ማውጣት ጥያቄዎችን በTelegram ያስተዳድሩ።"
)


def send_with_keyboard(endpoint: str, payload: dict, keyboard: dict) -> requests.Response:
    body = {**payload, "reply_markup": keyboard}
    return requests.post(
        f"https://api.telegram.org/bot{BOT_TOKEN}/{endpoint}",
        json=body,
        timeout=20,
    )


def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN is missing in environment variables.")

    try:
        head = requests.head(PHOTO_URL, timeout=10)
        print("PHOTO_CHECK:", head.status_code)
    except requests.RequestException as exc:
        print("PHOTO_CHECK_ERR:", exc)

    web_app_kb = {
        "inline_keyboard": [
            [{"text": "🚀 Open MelaApp", "web_app": {"url": WEBAPP_URL}}]
        ]
    }
    direct_miniapp_url = f"https://t.me/{BOT_USERNAME}/{MINIAPP_SHORT_NAME}"
    url_kb = {
        "inline_keyboard": [
            [{"text": "🚀 Open MelaApp", "url": direct_miniapp_url}]
        ]
    }

    photo_payload = {
        "chat_id": CHANNEL_ID,
        "photo": PHOTO_URL,
        "caption": CAPTION,
    }

    # 1) Try web_app button on sendPhoto
    r = send_with_keyboard("sendPhoto", photo_payload, web_app_kb)
    print("SEND_PHOTO_WEBAPP:", r.status_code, r.text)
    if r.ok:
        return

    # 2) Fallback: direct Mini App URL (t.me/<bot>/<short_name>) on sendPhoto
    r = send_with_keyboard("sendPhoto", photo_payload, url_kb)
    print("SEND_PHOTO_URL:", r.status_code, r.text)
    if r.ok:
        return

    # 3) Last fallback: sendMessage if photo URL is unreachable
    msg_payload = {
        "chat_id": CHANNEL_ID,
        "text": CAPTION,
    }
    r = send_with_keyboard("sendMessage", msg_payload, web_app_kb)
    print("SEND_MSG_WEBAPP:", r.status_code, r.text)
    if r.ok:
        return

    r = send_with_keyboard("sendMessage", msg_payload, url_kb)
    print("SEND_MSG_URL:", r.status_code, r.text)
    r.raise_for_status()


if __name__ == "__main__":
    main()
