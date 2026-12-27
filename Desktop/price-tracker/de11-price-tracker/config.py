from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    base_url: str = "https://books.toscrape.com"
    delay: float = 0.5
    max_retries: int = 3
    backoff_base: float = 1.0
    database_url: str = "postgresql://postgres:postgres@localhost:5432/de11"
    raw_dir: str = "raw"


settings = Settings()