from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Optional

class Settings(BaseSettings):
    openai_api_key: Optional[str] = None
    firebase_project_id: Optional[str] = None
    firebase_credentials_path: str = "./serviceAccountKey.json"
    model_name: str = "gpt-4o"
    
    class Config:
        env_file = ".env"

@lru_cache()
def get_settings():
    return Settings()