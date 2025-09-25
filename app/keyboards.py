from telebot import types

def main_menu():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row(types.KeyboardButton("📝 Ro'yxatdan o'tish"))
    kb.row(types.KeyboardButton("🛍 Mahsulotlar"), types.KeyboardButton("ℹ️ Yordam"))
    return kb

def share_contact_kb():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    contact_btn = types.KeyboardButton("📲 Telefonni ulashish", request_contact=True)
    kb.add(contact_btn)
    kb.add(types.KeyboardButton("⬅️ Bekor qilish"))
    return kb