from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "ExamPulse AI"
    VECTOR_DB_PATH: str = "data/vector_store"
    UPLOAD_DIR: str = "data/raw_pdfs"
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
   

    class Config:
        env_file = ".env"

settings = Settings()