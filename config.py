# config.py
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    SCRAPER_API_KEY: str
    GROQ_API_KEY2: str   # naam client wale code se match, aur required

    # .env file load karne ke liye configuration
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",   # .env me extra keys hon to crash nahi hoga
    )

# Instance Create Karein
settings = Settings()