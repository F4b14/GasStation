from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    api_url: str = Field(default="https://integracion.copec.cl/stations?codEs=-1&company=-1&region=-1&comuna=-1")
    debug: bool = Field(default=False)

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()