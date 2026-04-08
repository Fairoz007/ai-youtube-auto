import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

BASE_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    APP_NAME: str = "StoryShorts AI"
    DATABASE_URL: str = "sqlite:///./storyshorts.db"
    SECRET_KEY: str = "yoursecretkey_change_me"
    REDIS_URL: str = "redis://localhost:6379/0"

    # Ollama config
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3"

    # API Keys
    YOUTUBE_API_KEY: Optional[str] = None
    YOUTUBE_CLIENT_ID: Optional[str] = None
    YOUTUBE_CLIENT_SECRET: Optional[str] = None

    # Storage Config
    STORAGE_DIR: str = str(BASE_DIR / "storage")
    VIDEOS_DIR: str = str(BASE_DIR / "storage" / "videos")
    AUDIO_DIR: str = str(BASE_DIR / "storage" / "audio")
    SUBTITLES_DIR: str = str(BASE_DIR / "storage" / "subtitles")
    OUTPUT_DIR: str = str(BASE_DIR / "storage" / "output")
    THUMBNAILS_DIR: str = str(BASE_DIR / "storage" / "thumbnails")
    MUSIC_DIR: str = str(BASE_DIR / "storage" / "music")

    # App Settings
    DEFAULT_STORY_DURATION: int = 60
    DEFAULT_SUBTITLE_STYLE: str = "TikTok Bold"
    DEFAULT_VOICE: str = "Male Deep"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()

# Ensure storage directories exist
os.makedirs(settings.VIDEOS_DIR, exist_ok=True)
os.makedirs(settings.AUDIO_DIR, exist_ok=True)
os.makedirs(settings.SUBTITLES_DIR, exist_ok=True)
os.makedirs(settings.OUTPUT_DIR, exist_ok=True)
os.makedirs(settings.THUMBNAILS_DIR, exist_ok=True)
os.makedirs(settings.MUSIC_DIR, exist_ok=True)
