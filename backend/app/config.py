from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    # Database
    # Try to load from .env, fallback to default
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/finsage"
    
    # LM Studio
    LM_STUDIO_BASE_URL: str = "http://localhost:1234/v1"
    # Model name - update this to match your loaded model in LM Studio
    # Example: "deepseek/deepseek-r1-0528-qwen3-8b" or check LM Studio for exact name
    LM_STUDIO_MODEL: str = "local-llm"  # Override in .env file
    
    # Pathway
    PATHWAY_DATA_DIR: str = "./pathway_data"
    
    # Storage
    UPLOAD_DIR: str = "./uploads"
    USE_S3: bool = False
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    AWS_S3_BUCKET: Optional[str] = None
    AWS_REGION: Optional[str] = None
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

