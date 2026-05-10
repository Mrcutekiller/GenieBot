import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
    GOOGLE_AI_API_KEY = os.getenv("GOOGLE_AI_API_KEY")
    
    TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
    TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
    
    YOUTUBE_CLIENT_ID = os.getenv("YOUTUBE_CLIENT_ID")
    YOUTUBE_CLIENT_SECRET = os.getenv("YOUTUBE_CLIENT_SECRET")
    YOUTUBE_REFRESH_TOKEN = os.getenv("YOUTUBE_REFRESH_TOKEN")
    
    TIKTOK_CLIENT_KEY = os.getenv("TIKTOK_CLIENT_KEY")
    TIKTOK_CLIENT_SECRET = os.getenv("TIKTOK_CLIENT_SECRET")
    
    COMFYUI_HOST = os.getenv("COMFYUI_HOST", "http://127.0.0.1:8188")
    DATABASE_PATH = os.getenv("DATABASE_PATH", "./data/agent.db")
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    MAX_VIDEO_LENGTH = int(os.getenv("MAX_VIDEO_LENGTH", "60"))
    TARGET_PLATFORMS = os.getenv("TARGET_PLATFORMS", "youtube,tiktok").split(",")