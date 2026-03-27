from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg2://postgres:postgres@localhost:5432/po_management"
    allow_sqlite_fallback: bool = False
    jwt_secret_key: str = "change_this_to_a_strong_secret"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 120
    app_username: str = "admin"
    app_password: str = "admin123"
    allow_temp_login: bool = False

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
