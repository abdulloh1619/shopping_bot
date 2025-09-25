from telebot import TeleBot
from app.config import settings
from app.database.db import Database

# Bot va DB ni bitta joyda yaratamiz — modul darajasida yagona instance
bot = TeleBot(settings.BOT_TOKEN, parse_mode="HTML")
db = Database("bot.db")  # SQLite fayli loyiha ildizida yaratiladi