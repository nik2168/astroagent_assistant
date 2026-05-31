from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


# Auto-routes to an available free model (tool-calling capable)
OPENROUTER_DEFAULT_MODEL = "openrouter/free"
# Pin a specific free model instead, e.g. nvidia/nemotron-nano-9b-v2:free


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    llm_provider: str = "openrouter"
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    openrouter_api_key: str = ""
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    openrouter_site_url: str = "http://localhost:5173"
    openrouter_app_name: str = "AstroAgent"
    model: str = OPENROUTER_DEFAULT_MODEL
    database_url: str = "sqlite:///./astroagent.db"
    max_agent_steps: int = 8
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
