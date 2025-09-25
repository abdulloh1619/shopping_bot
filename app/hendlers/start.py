from telebot import types
from app.loader import bot, db
from app.keyboards import main_menu
from app.config import settings

WELCOME = (
    "Assalomu alaykum! 👋\n"
    "<b>Katta Telegram Bot</b> loyihasiga xush kelibsiz.\n\n"
    "Bu botda ro'yxatdan o'tish, mahsulotlar va sotuvlar bo'ladi.\n"
    "Boshlash uchun quyidagi tugmalardan foydalaning."
)

@bot.message_handler(commands=["start", "help"])
def cmd_start(message):
    user = message.from_user
    db.upsert_user(
        user_id=user.id,
        full_name=f"{user.first_name or ''} {user.last_name or ''}".strip(),
        username=user.username or None,
        phone=None,
        is_admin=(user.id in settings.ADMIN_IDS)
    )
    bot.send_message(
        chat_id=message.chat.id,
        text=WELCOME,
        reply_markup=main_menu()
    )

@bot.message_handler(regexp=r"^ℹ️ Yordam$")
def show_help(message):
    bot.send_message(
        message.chat.id,
        "Yordam bo'limi: /start — boshlash, /admin — admin menyusi (faqat adminlar)."
    )