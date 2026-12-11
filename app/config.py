import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings:
    app_env: str = os.getenv("APP_ENV", "development")
    app_secret: str = os.getenv("APP_SECRET", "dev-only-change-me")
    jwt_secret: str = os.getenv("JWT_SECRET", "dev-only-jwt-change-me")
    jwt_algorithm: str = os.getenv("JWT_ALGORITHM", "HS256")
    jwt_expiration_minutes: int = int(os.getenv("JWT_EXPIRATION_MINUTES", "480"))
    database_path: Path = BASE_DIR / os.getenv("DATABASE_PATH", "Database/workforce.db")


settings = Settings()
