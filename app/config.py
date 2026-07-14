from pydantic_settings import BaseSettings
from pydantic import ConfigDict
import os

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./database/edugenie.db"
    SECRET_KEY: str = "9a15f9bdf3d2e38c7f215d2a3f721e90ef8cf87ea93ef9081e7d23a45c38de0b"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 120
    GEMINI_API_KEY: str = ""

    model_config = ConfigDict(
        env_file=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
