from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    smtp_username: str
    smtp_password: SecretStr
    smtp_host: str = "mail.gmx.de"
    smtp_port: int = 587
    frontend_base_url: str = "http://localhost:5173"
    jwt_secret_key: str
    access_token_expire_minutes: int = 30
    run_unittests_on_startup: bool = True

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
