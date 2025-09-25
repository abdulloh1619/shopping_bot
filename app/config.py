import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass
class Settings:
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "").strip()
    ADMIN_IDS: list[int] = None

    def __post_init__(self):
        admin_raw = os.getenv("ADMIN_IDS", "")
        if admin_raw.strip():
            self.ADMIN_IDS = [int(x.strip()) for x in admin_raw.split(",") if x.strip().isdigit()]
        else:
            self.ADMIN_IDS = []

        if not self.BOT_TOKEN:
            raise RuntimeError("BOT_TOKEN .env faylida ko'rsatilmagan!")

settings = Settings()