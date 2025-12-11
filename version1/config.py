"""
Configuration settings for People's Food Platform
"""
from pathlib import Path
import os

# Database
SQLALCHEMY_DATABASE_URL = "sqlite:///./peoples_food.db"

# Security
SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"

# API
API_TITLE = "People's Food API"
API_VERSION = "1.0.0"

# Paths
BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
INDEX_FILE = STATIC_DIR / "index.html"

# PayPal (read from environment - set these on Heroku and locally)
PAYPAL_CLIENT_ID = os.getenv("PAYPAL_CLIENT_ID")
PAYPAL_CLIENT_SECRET = os.getenv("PAYPAL_CLIENT_SECRET")
# PayPal mode: 'sandbox' or 'live'
PAYPAL_MODE = os.getenv("PAYPAL_MODE", "sandbox")
# Webhook ID for verifying webhooks (from your PayPal app webhook configuration)
PAYPAL_WEBHOOK_ID = os.getenv("PAYPAL_WEBHOOK_ID")
