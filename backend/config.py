
"""
ZoomIntern - Central Backend Configuration

All environment variables are loaded from backend/.env.
Never commit .env or expose secret values in API responses.
"""

import os
from dataclasses import dataclass
from pathlib import Path
from typing import List

from dotenv import load_dotenv


# ---------------------------------------------------------
# PATHS AND ENVIRONMENT
# ---------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / ".env"

load_dotenv(ENV_FILE)


def _get_bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)

    if value is None:
        return default

    return value.strip().lower() in {"1", "true", "yes", "on"}


def _get_list(name: str, default: str = "") -> List[str]:
    value = os.getenv(name, default)

    return [
        item.strip().rstrip("/")
        for item in value.split(",")
        if item.strip()
    ]


# ---------------------------------------------------------
# APPLICATION SETTINGS
# ---------------------------------------------------------

@dataclass(frozen=True)
class Settings:

    # Application
    app_name: str
    app_env: str
    debug: bool

    # Database
    mongo_url: str
    db_name: str

    # Security
    jwt_secret: str
    jwt_algorithm: str
    access_token_expire_minutes: int

    # Admin
    admin_email: str
    admin_password: str
    ceo_name: str
    ceo_title: str

    # Frontend / CORS
    frontend_url: str
    public_base_url: str
    allowed_origins: List[str]

    # Email
    email_provider: str
    resend_api_key: str
    email_from_email: str
    email_from_name: str
    email_reply_to: str

    # Optional SMTP configuration
    gmail_user: str
    gmail_app_password: str

    # Optional object storage
    storage_url: str
    emergent_key: str

    # Payment gateway - configure when payment module is integrated
    payment_provider: str
    razorpay_key_id: str
    razorpay_key_secret: str
    razorpay_webhook_secret: str

    @classmethod
    def from_env(cls) -> "Settings":

        return cls(
            # Application
            app_name=os.getenv("APP_NAME", "ZoomIntern"),
            app_env=os.getenv("APP_ENV", "development").lower(),
            debug=_get_bool("DEBUG", False),

            # Database
            mongo_url=os.getenv("MONGO_URL", "").strip(),
            db_name=os.getenv("DB_NAME", "zoomintern").strip(),

            # Security
            jwt_secret=os.getenv("JWT_SECRET", "").strip(),
            jwt_algorithm=os.getenv("JWT_ALGORITHM", "HS256"),
            access_token_expire_minutes=int(
                os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60")
            ),

            # Admin
            admin_email=os.getenv("ADMIN_EMAIL", "").strip().lower(),
            admin_password=os.getenv("ADMIN_PASSWORD", ""),
            ceo_name=os.getenv("CEO_NAME", "ZoomIntern"),
            ceo_title=os.getenv("CEO_TITLE", "Founder"),

            # Frontend / CORS
            frontend_url=os.getenv(
                "FRONTEND_URL",
                "https://zoomintern.online"
            ).rstrip("/"),

            public_base_url=os.getenv(
                "PUBLIC_BASE_URL",
                "https://zoomintern.online"
            ).rstrip("/"),

            allowed_origins=_get_list(
                "ALLOWED_ORIGINS",
                (
                    "https://zoomintern.online,"
                    "https://www.zoomintern.online,"
                    "https://zoomintern.vercel.app,"
                    "http://localhost:3000,"
                    "http://localhost:5173"
                )
            ),

            # Email
            email_provider=os.getenv("EMAIL_PROVIDER", "resend").lower(),
            resend_api_key=os.getenv("RESEND_API_KEY", ""),
            email_from_email=os.getenv("EMAIL_FROM_EMAIL", ""),
            email_from_name=os.getenv("EMAIL_FROM_NAME", "ZoomIntern"),
            email_reply_to=os.getenv("EMAIL_REPLY_TO", ""),

            # Optional SMTP
            gmail_user=os.getenv("GMAIL_USER", ""),
            gmail_app_password=os.getenv("GMAIL_APP_PASSWORD", ""),

            # Optional storage
            storage_url=os.getenv("STORAGE_URL", ""),
            emergent_key=os.getenv("EMERGENT_KEY", ""),

            # Payments
            payment_provider=os.getenv("PAYMENT_PROVIDER", "razorpay").lower(),
            razorpay_key_id=os.getenv("RAZORPAY_KEY_ID", ""),
            razorpay_key_secret=os.getenv("RAZORPAY_KEY_SECRET", ""),
            razorpay_webhook_secret=os.getenv("RAZORPAY_WEBHOOK_SECRET", ""),
        )

    def validate_core(self) -> None:
        """
        Validate essential settings before starting the API.

        Call this during application startup after the existing
        environment variables have been migrated to this config.
        """

        errors = []

        if not self.mongo_url:
            errors.append("MONGO_URL is missing")

        if not self.db_name:
            errors.append("DB_NAME is missing")

        if not self.jwt_secret:
            errors.append("JWT_SECRET is missing")

        if self.jwt_secret and len(self.jwt_secret) < 32:
            errors.append("JWT_SECRET must contain at least 32 characters")

        if not self.admin_email:
            errors.append("ADMIN_EMAIL is missing")

        if not self.admin_password:
            errors.append("ADMIN_PASSWORD is missing")

        if errors:
            raise RuntimeError(
                "ZoomIntern configuration error:\n- "
                + "\n- ".join(errors)
            )


# ---------------------------------------------------------
# SINGLE SETTINGS INSTANCE
# ---------------------------------------------------------

settings = Settings.from_env()
