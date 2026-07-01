import os


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dreampath-dev-secret")
    DEBUG = os.getenv("FLASK_DEBUG", "0").lower() in {"1", "true", "yes", "on"}
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "dreampath")
    CLIENT_URL = os.getenv("CLIENT_URL", "http://localhost:5173")
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "gemma4:e2b")
    DEFAULT_ROADMAP_WEEKS = int(os.getenv("DEFAULT_ROADMAP_WEEKS", "16"))

    # Firebase configuration
    FIREBASE_CREDENTIALS_PATH = os.getenv("FIREBASE_CREDENTIALS_PATH", "")
    FIREBASE_PROJECT_ID = os.getenv("FIREBASE_PROJECT_ID", "")
