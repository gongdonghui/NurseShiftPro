from functools import lru_cache
from pydantic import AnyHttpUrl, Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "NurseShift Pro"
    database_url: str = Field(
        default="postgresql+asyncpg://postgres:postgres@db:5432/nurseshift",
        validation_alias="DATABASE_URL",
    )
    jwt_secret_key: str = Field(default="// TODO: set secure secret", alias="JWT_SECRET_KEY")
    jwt_algorithm: str = "HS256"
    access_token_exp_minutes: int = 60
    refresh_token_exp_days: int = 30
    cors_origins: list[AnyHttpUrl] | list[str] = ["*"]
    storekit_shared_secret: str = "// TODO: app store secret"

    model_config = {"env_file": ".env", "case_sensitive": False}


@lru_cache
def get_settings() -> "Settings":
    return Settings()


settings = get_settings()
