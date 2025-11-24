import os
from dotenv import load_dotenv

load_dotenv()


def _env_bool(name: str, default: str = "0") -> bool:
    """Read a boolean flag from the environment with sensible defaults."""
    value = os.getenv(name, default)
    if value is None:
        value = default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _env_int(name: str, default: int) -> int:
    """Read an integer from the environment (fallback to default on errors)."""
    try:
        return int(os.getenv(name, default))
    except (TypeError, ValueError):
        return default


# Bot token from BotFather
BOT_TOKEN = os.getenv("BOT_TOKEN", "8425039825:AAEWPBLReWidEzXFfPWiA4pjxI7M43opiVQ")

# Bot username (without @)
BOT_USERNAME = os.getenv("BOT_USERNAME", "@Manga_GG_bot")

# Admin IDs - replace with real admin Telegram IDs
ADMINS = [802978542 , 5499596449 , 885826488 , 6002362682]

# Admin group ID for payment verifications (replace with your group ID)
ADMIN_GROUP_ID = -1003248776640  # Replace with real group ID

# Payment settings
PAYMENT_CARD_NUMBER = "8600 1234 5678 9012"  # Default card number (Card 1)
PAYMENT_CARD_OWNER = "ALISHER VALIYEV"  # Default card owner name (Card 1)

# Second payment card
PAYMENT_CARD_NUMBER_2 = os.getenv("PAYMENT_CARD_NUMBER_2", "8600 9876 5432 1098")  # Card 2
PAYMENT_CARD_OWNER_2 = os.getenv("PAYMENT_CARD_OWNER_2", "JAVOHIR RAHIMOV")  # Card owner 2

MONTHLY_PRICE = "15,000"  # Monthly subscription price

# Mini-app URL (must be HTTPS for Telegram WebApp buttons).
# Override via MINI_APP_URL env if you host elsewhere.
MINI_APP_URL = os.getenv("MINI_APP_URL", "https://bd441bd2a9e5.ngrok-free.app/")

# Backend host/port configuration
BACKEND_PORT = os.getenv("BACKEND_PORT", "9100")
DEFAULT_BACKEND_URL = f"http://localhost:{BACKEND_PORT}"

# Backend API URL (for bot to call FastAPI)
BACKEND_URL = os.getenv("BACKEND_URL", DEFAULT_BACKEND_URL)

# Media proxy URL (backend endpoint that serves files from cloud storage)
# Use ngrok backend when available so WebApp can load images outside localhost.
DEFAULT_MEDIA_BASE_URL = f"{BACKEND_URL.rstrip('/')}/media"
MEDIA_BASE_URL = os.getenv("MEDIA_BASE_URL", DEFAULT_MEDIA_BASE_URL)

# Database configuration
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "manga_bot")
DB_USER = os.getenv("DB_USER", "postgres")       
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres") 

# Database URL for asyncpg
DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Cloud Storage (Cloudflare R2 / S3-compatible)
# Primary Cloud (Cloud 1)
S3_BUCKET = os.getenv("S3_BUCKET", "manga-storage")
S3_ACCESS_KEY = os.getenv("S3_ACCESS_KEY", "")
S3_SECRET_KEY = os.getenv("S3_SECRET_KEY", "")
S3_ENDPOINT = os.getenv("S3_ENDPOINT", "")
S3_REGION = os.getenv("S3_REGION", "auto")

# Secondary Cloud (Cloud 2)
S3_BUCKET_2 = os.getenv("S3_BUCKET_2", "manga-storage-2")
S3_ACCESS_KEY_2 = os.getenv("S3_ACCESS_KEY_2", "")
S3_SECRET_KEY_2 = os.getenv("S3_SECRET_KEY_2", "")
S3_ENDPOINT_2 = os.getenv("S3_ENDPOINT_2", "")
S3_REGION_2 = os.getenv("S3_REGION_2", "auto")

# Tertiary Cloud (Cloud 3)
S3_BUCKET_3 = os.getenv("S3_BUCKET_3", "manga-storage-3")
S3_ACCESS_KEY_3 = os.getenv("S3_ACCESS_KEY_3", "")
S3_SECRET_KEY_3 = os.getenv("S3_SECRET_KEY_3", "")
S3_ENDPOINT_3 = os.getenv("S3_ENDPOINT_3", "")
S3_REGION_3 = os.getenv("S3_REGION_3", "auto")

# Active cloud storage (1, 2, or 3)
ACTIVE_CLOUD_STORAGE = _env_int("ACTIVE_CLOUD_STORAGE", 1)
S3_VALIDATE_ON_START = _env_bool("S3_VALIDATE_ON_START", "0")
S3_CONNECT_TIMEOUT = _env_int("S3_CONNECT_TIMEOUT", 3)
S3_READ_TIMEOUT = _env_int("S3_READ_TIMEOUT", 5)
S3_MAX_RETRIES = _env_int("S3_MAX_RETRIES", 1)

# Free chapters configuration
FREE_CHAPTERS = 3  # Users can read chapters 1-3 for free without subscription

# Donation settings (Buy me a coffee)
ADMIN_NAME = os.getenv("ADMIN_NAME", "Admin Name")  # Admin name for donations
CARD_OR_ACCOUNT = os.getenv("CARD_OR_ACCOUNT", "8600 0000 0000 0000")  # Card/account number for donations
PAYMENT_PROVIDER_URL = os.getenv("PAYMENT_PROVIDER_URL", "Click / Payme / Uzum")  # Payment provider name
ADMIN_PAYMENT_URL = os.getenv("ADMIN_PAYMENT_URL", "https://example.com/donate")  # Direct payment link (web/QR/bank link)
