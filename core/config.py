from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str 
    debug: bool
    database_url: str 

    secret: str
    access_token_expire_minutes: int
    refresh_token_expire_days: int
    algorithm: str

    model_config = SettingsConfigDict(env_file='.env', extra='ignore')

settings = Settings()