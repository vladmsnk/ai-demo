import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")

CHROMA_DB_PATH = "./data/chroma_db"
AUDIO_PATH = "./data/audio"
CONSULTATIONS_PATH = "./data/consultations.json"

MAX_CONTEXT_QUESTIONS = 3
