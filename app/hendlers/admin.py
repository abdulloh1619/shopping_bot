from app.loader import bot, db
from app.config import settings

@bot.message_handler(commands=["admin"])
def admin_panel(message):
    if message.from_user.id not in settings.ADMIN_IDS:
        bot.reply_to(message, "⛔️ Bu bo'lim faqat adminlar uchun.")
        return

    u = db.get_user(message.from_user.id)
    txt = (
        "🛡 <b>Admin menyu</b>\n"
        f"Ism: <code>{u.get('full_name') if u else ''}</code>\n"
        f"Telefon: <code>{u.get('phone') if u else ''}</code>"
    )
    bot.send_message(message.chat.id, txt)