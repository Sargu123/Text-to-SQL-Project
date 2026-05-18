from pydantic_settings import BaseSettings, SettingsConfigDict
import http

class Settings(BaseSettings):

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

    DATABASE_URL: str

    OLLAMA_API_KEY: str | None = None

    DEBUG: bool = True

    OLLAMA_BASE_URL: str = "http://localhost:11434"

    OLLAMA_MODEL: str = ""

    MAX_RETRY: int = 1

settings = Settings()