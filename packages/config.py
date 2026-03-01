from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = Field(default="dev", alias="APP_ENV")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    api_port: int = Field(default=8000, alias="API_PORT")

    antropic_api_key: str = Field(default="", alias="ANTROPIC_API_KEY")
    antropic_model: str = Field(default="claude-3-5-sonnet-20241022", alias="ANTROPIC_MODEL")

    database_url: str = Field(default="", alias="DATABASE_URL")

    supabase_url: str = Field(default="", alias="SUPABASE_URL")
    supabase_key: str = Field(default="", alias="SUPABASE_KEY")

    otel_service_name: str = Field(default="sales-chatbot-agent-team", alias="OTEL_SERVICE_NAME")
    otel_exporter_otlp_endpoint: str = Field(default="", alias="OTEL_EXPORTER_OTLP_ENDPOINT")

settings = Settings()