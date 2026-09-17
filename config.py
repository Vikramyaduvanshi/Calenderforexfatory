from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    SCRAPER_API_KEY: str


    # .env file load karne ke liye configuration
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

# Instance Create Karein
settings = Settings()