import asyncio
import os
import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
WEBAPP_URL = os.environ.get("WEBAPP_URL", "https://johnmoney09.github.io/melaapp/")
WELCOME_PHOTO_URL = os.environ.get(
    "WELCOME_PHOTO_URL",
    "https://johnmoney09.github.io/melaapp/welcome.png",
)
SUPABASE_URL = os.environ.get("SUPABASE_URL", "")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "")
REFERRAL_BONUS = 100


def sb_headers():
    return {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Content-Type": "application/json",
        "Prefer": "return=representation",
    }


def get_user(tg_id: str):
    if not SUPABASE_URL or not SUPABASE_KEY:
        return None
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/mela_users?tg_user_id=eq.{tg_id}",
        headers=sb_headers(),
        timeout=10,
    )
    data = r.json() if r.ok else []
    return data[0] if data else None


def upsert_user(payload: dict):
    if not SUPABASE_URL or not SUPABASE_KEY:
        return
    headers = sb_headers()
    headers["Prefer"] = "resolution=merge-duplicates,return=representation"
    requests.post(
        f"{SUPABASE_URL}/rest/v1/mela_users?on_conflict=tg_user_id",
        headers=headers,
        json=payload,
        timeout=10,
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    tg_id = str(user.id)
    first_name = user.first_name or "ተጠቃሚ"

    ref_by = None
    if context.args:
        arg = context.args[0]
        if arg.startswith("ref_"):
            candidate = arg.replace("ref_", "", 1).strip()
            if candidate and candidate != tg_id:
                ref_by = candidate

    existing = get_user(tg_id)
    if not existing:
        upsert_user({
            "tg_user_id": tg_id,
            "first_name": first_name,
            "balance": 0,
            "total_earned": 0,
            "completed_tasks": 0,
            "channel_claimed": False,
            "referrals": 0,
            "referred_by": ref_by,
        })
        if ref_by:
            inviter = get_user(ref_by)
            if inviter:
                upsert_user({
                    "tg_user_id": ref_by,
                    "first_name": inviter.get("first_name"),
                    "balance": int(inviter.get("balance", 0)) + REFERRAL_BONUS,
                    "total_earned": int(inviter.get("total_earned", 0)) + REFERRAL_BONUS,
                    "completed_tasks": int(inviter.get("completed_tasks", 0)),
                    "channel_claimed": bool(inviter.get("channel_claimed", False)),
                    "referrals": int(inviter.get("referrals", 0)) + 1,
                    "referred_by": inviter.get("referred_by"),
                })

    app_url = f"{WEBAPP_URL}?startapp=ref_{tg_id}"
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🚀 Open MelaApp", web_app=WebAppInfo(url=app_url))]
    ])

    caption = (
        "<b>Welcome to MelaApp 🎉</b>\n"
        "Complete available tasks, track your rewards and manage withdrawals directly in Telegram.\n\n"
        "እንኳን ወደ <b>MelaApp</b> በደህና መጡ! 🎉\n"
        "ያሉትን ተግባራት ይስሩ፣ ሽልማቶችዎን ይከታተሉ እና የገንዘብ ማውጣት ጥያቄዎችን በTelegram ያስተዳድሩ።"
    )

    try:
        await update.message.reply_photo(
            photo=WELCOME_PHOTO_URL,
            caption=caption,
            parse_mode="HTML",
            reply_markup=keyboard,
        )
    except Exception:
        await update.message.reply_text(
            text=caption,
            parse_mode="HTML",
            reply_markup=keyboard,
        )


def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN is missing")
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.run_polling()


if __name__ == "__main__":
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    main()
