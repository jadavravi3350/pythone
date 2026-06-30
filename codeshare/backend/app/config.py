import os
from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    PROJECT_NAME: str = "CodeShare API"
    API_V1_STR: str = "/api/v1"
    
    JWT_SECRET: str = "supersecretjwtkeyforcodeshareappdevelopment123!"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 hours
    
    # Fallback to SQLite
    DATABASE_URL: str = "sqlite+aiosqlite:///./codeshare.db"
    
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ]

    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
