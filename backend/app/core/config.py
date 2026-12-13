from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # 默认值用于本地开发；在 .env 或 docker-compose 里配了同名变量就会自动覆盖
    DATABASE_URL: str = "sqlite:///../database/taskflow.db"
    JWT_SECRET_KEY: str = "replace-this-with-a-32-chars-long-random-secret-key"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_DAYS: int = 7

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()