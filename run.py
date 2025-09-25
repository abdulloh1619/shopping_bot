from  app import *
from app.loader import bot
from app.utils.logger import setup_logging

if __name__ == "__main__":
    setup_logging()
    print("Bot polling started...")
    bot.infinity_polling(skip_pending=True)