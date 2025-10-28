from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    jwt_secret: str = "dummy"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60
    database_url: str = "sqlite:///bank.db"

    model_config = SettingsConfigDict(
        env_file=".env", env_prefix="", case_sensitive=False
    )


settings = AppSettings()
