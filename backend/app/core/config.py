from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "Wild Leaf Café HRMS"
    database_url: str = "sqlite:///./wild_leaf_dev.db"
    secret_key: str = "development-only-change-this-secret"
    access_token_expire_minutes: int = 60 * 8
    bootstrap_admin_email: str = "owner@wildleafcafe.example"
    bootstrap_admin_password: str = "ChangeMe-Immediately-123!"
    cors_origins: str = "http://localhost:5173"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()

# Render and other hosts commonly provide postgresql:// URLs. This project
# uses psycopg v3, so explicitly select SQLAlchemy's psycopg dialect.
if settings.database_url.startswith("postgres://"):
    settings.database_url = settings.database_url.replace("postgres://", "postgresql+psycopg://", 1)
elif settings.database_url.startswith("postgresql://"):
    settings.database_url = settings.database_url.replace("postgresql://", "postgresql+psycopg://", 1)
