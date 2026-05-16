from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./pentora.db"
    clerk_jwt_issuer: str = ""        # e.g. https://clean-cat-12.clerk.accounts.dev
    clerk_jwt_audience: str = ""      # optional
    clerk_secret_key: str = ""        # for backend API calls (sync users)
    clerk_webhook_secret: str = ""

    stripe_secret_key: str = ""
    stripe_webhook_secret: str = ""
    stripe_price_starter: str = ""
    stripe_price_pro: str = ""
    stripe_price_team: str = ""

    frontend_url: str = "http://localhost:3001"
    dev_mode: bool = True             # bypass JWT verify when True (DEV ONLY)


settings = Settings()
