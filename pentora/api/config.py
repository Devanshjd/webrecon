from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./pentora.db"

    # Clerk (production auth)
    clerk_jwt_issuer: str = ""        # e.g. https://clean-cat-12.clerk.accounts.dev
    clerk_jwt_audience: str = ""      # optional
    clerk_secret_key: str = ""        # for backend API calls (sync users)
    clerk_webhook_secret: str = ""

    # Stripe
    stripe_secret_key: str = ""
    stripe_webhook_secret: str = ""
    stripe_price_starter: str = ""
    stripe_price_pro: str = ""
    stripe_price_team: str = ""

    # Email — Resend takes priority; falls back to SMTP if no Resend key.
    resend_api_key: str = ""
    email_from: str = "Pentora <no-reply@pentora.io>"
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_starttls: bool = True

    frontend_url: str = "http://localhost:3001"
    dev_mode: bool = True             # bypass JWT verify when True (DEV ONLY)


settings = Settings()
