from telebot import types
from app.loader import bot, db
from app.keyboards import share_contact_kb

@bot.message_handler(regexp=r"^📝 Ro'yxatdan o'tish$")
def registration_entry(message):
    bot.send_message(
        message.chat.id,
        "Ro'yxatdan o'tish uchun telefon raqamingizni ulashing:",
        reply_markup=share_contact_kb()
    )

@bot.message_handler(content_types=["contact"])
def save_contact(message):
    if not message.contact:
        return
    contact = message.contact
    # Agar foydalanuvchi boshqa odamning kontaktini ulashsa, foydalanuvchining o'zi bilan mos kelmasligi mumkin.
    # Odatda o'z kontaktini ulashish tugmasi ishlatiladi.
    user_id = message.from_user.id
    if getattr(contact, "user_id", None) and contact.user_id != user_id:
        bot.reply_to(message, "Iltimos, o'z telefon raqamingizni ulashing.")
        return

    full_name = f"{message.from_user.first_name or ''} {message.from_user.last_name or ''}".strip()
    username = message.from_user.username or None
    phone = contact.phone_number

    db.upsert_user(user_id=user_id, full_name=full_name, username=username, phone=phone)
    bot.send_message(
        message.chat.id,
        "✅ Telefon raqamingiz saqlandi! Ro'yxatdan o'tish yakunlandi.",
        reply_markup=types.ReplyKeyboardRemove()
    )