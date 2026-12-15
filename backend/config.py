import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    TIDB_HOST = os.getenv("TIDB_HOST")
    TIDB_PORT = int(os.getenv("TIDB_PORT", "4000"))
    TIDB_USER = os.getenv("TIDB_USER")
    TIDB_PASSWORD = os.getenv("TIDB_PASSWORD")
    TIDB_DATABASE = os.getenv("TIDB_DATABASE", "test")

    GENAI_API_KEY = os.getenv("GENAI_API_KEY")
    GENAI_BASE_URL = os.getenv("GENAI_BASE_URL")
    GENAI_MODEL = os.getenv("GENAI_MODEL")

    EMBEDDING_MODEL = os.getenv(
        "EMBEDDING_MODEL",
        "text-embedding-3-small"
    )

    EMBEDDING_BASE_URL = (
        os.getenv("EMBEDDING_BASE_URL")
        or GENAI_BASE_URL
    )

    EMBEDDING_API_KEY = (
        os.getenv("EMBEDDING_API_KEY")
        or GENAI_API_KEY
    )

    APP_SECRET = os.getenv("APP_SECRET", "")

    FRONTEND_URL = os.getenv(
        "FRONTEND_URL",
        "http://127.0.0.1:5500"
    )

    CHROMA_PATH = os.getenv(
        "CHROMA_PATH",
        "./chroma_data"
    )


settings = Settings()

if len(settings.APP_SECRET) < 32:
    raise RuntimeError(
        "APP_SECRET must contain at least 32 characters"
    )