from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    access_token: str
    ig_user_id: str
    gemini_api_key: str

    class Config:
        env_file = ".env"

settings = Settings()