from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "ShopForge SaaS API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Database
    # Switch to PostgreSQL: postgresql+psycopg2://user:password@localhost:5432/shopforge
    DATABASE_URL: str = "sqlite:///./shopforge.db"

    # Security
    SECRET_KEY: str = "super-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # Pagination
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()
