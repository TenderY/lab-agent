from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    DATABASE_URL: str
    JWT_SECRET_KEY: str
    JWT_EXPIRE_HOURS: int = 24
    JWT_ALGORITHM: str = "HS256"

    DEEPSPEEK_API_KEY: str
    DEEPSPEEK_MODEL_NAME: str
    DEEPSPEEK_BASE_URL: str

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8"
    )

settings = Settings()

UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
MAX_UPLOAD_SIZE = 100 * 1024 * 1024  # 100MB

ALLOWED_FILE_EXTENSIONS = {
    ".jpg", 
    ".jpeg", 
    ".png", 
    ".gif", 
    ".bmp", 
    ".pdf", 
    ".doc", 
    ".docx", 
    ".xls", 
    ".xlsx", 
    ".ppt", 
    ".pptx", 
    ".txt",
    ".zip",
}