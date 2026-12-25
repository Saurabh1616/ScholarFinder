"""
ScholarFinder Configuration
"""

import os

class Config:
    SITE_URL = "https://myscholarfinder.vercel.app"
    SECRET_KEY = os.environ.get("SECRET_KEY", "scholarfinder-secret-key-prod-2026")
    DATABASE = os.path.join(os.path.dirname(__file__), "data", "scholarfinder.db")
    DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1"
    TESTING = False
    PORT = int(os.environ.get("PORT", 5000))

class TestingConfig(Config):
    TESTING = True
    DEBUG = True
    DATABASE = ":memory:"
