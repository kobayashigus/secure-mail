from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    ENVIRONMENT: str
    DATABASE_URL: str

    class Config:
        env_file = ".env"
        extra="ignore"

settings = Settings()
