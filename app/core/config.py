from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "Repuestos API"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"

    DATABASE_URL: str

    GOOGLE_CLIENT_ID: str
    ADMIN_GOOGLE_EMAIL: str
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 60
    CORS_ORIGINS: str = (
        "http://localhost:5173,"
        "http://127.0.0.1:5173,"
        "https://repuestos-palacios-frontend-a0kzr48a0-faroemilianos-projects.vercel.app"
    )

    def es_email_admin(self, email: str) -> bool:
        emails_autorizados = {
            valor.strip().lower()
            for valor in self.ADMIN_GOOGLE_EMAIL.split(",")
            if valor.strip()
        }
        return email.strip().lower() in emails_autorizados

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
