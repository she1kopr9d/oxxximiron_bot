import pydantic_settings


class Settings(pydantic_settings.BaseSettings):
    TG_TOKEN: str
    TOKEN: str


settings = Settings()
