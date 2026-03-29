import os


class Config:
    """Flask configuration"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    DEBUG = os.environ.get('FLASK_ENV') == 'development'
    TESTING = False
    
    # Weather API configuration
    WEATHER_API_TIMEOUT = 10  # seconds
