from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Uni Activ API"
    app_env: str = "development"
    database_url: str = (
        "postgresql+asyncpg://uniactiv:uniactiv_dev_password@localhost:5432/uniactiv"
    )
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:8100"]
    admin_api_token: str = "change-me-in-local-env"
    # Display time zone: "today", "this week" and calendar days are computed here.
    app_tz: str = "Europe/Warsaw"

    model_config = SettingsConfigDict(
        env_file=("../.env", ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
