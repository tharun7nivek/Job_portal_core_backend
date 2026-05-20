"""Environment-backed configuration for the core backend."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Database and JWT settings loaded from environment variables."""

    database_hostname: str
    database_port: str
    database_password: str
    database_name: str
    database_username: str
    secret_key: str = "change-me"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    class Config:
        """Pydantic settings source configuration."""

        env_file = ".env"


settings = Settings()
