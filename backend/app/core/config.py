from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Core app
    app_name: str = "TaxFlow"
    environment: str = "development"
    debug: bool = True

    # Database
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "taxflow"
    postgres_user: str = "taxflow"
    postgres_password: str = "taxflow"

    # AI
    ai_provider: str | None = None  # "openai" or "ollama"
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.1"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+asyncpg://{self.postgres_user}:"
            f"{self.postgres_password}@{self.postgres_host}:"
            f"{self.postgres_port}/{self.postgres_db}"
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()

