import os
from datetime import timedelta

class Config:
    """Base configuration"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'phishing-detection-secret-key-2024'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///phishing_detection.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Session configuration
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # Gmail API
    GMAIL_SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
    
    # ML Model settings
    MODEL_PATH = 'ml_model/aepdf_model.pkl'
    VECTORIZER_PATH = 'ml_model/tfidf_vectorizer.pkl'
    
    # Email settings
    MAX_EMAILS_FETCH = 50
    EMAIL_BATCH_SIZE = 10

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    SESSION_COOKIE_SECURE = False
    # Use SQLite for development
    SQLALCHEMY_DATABASE_URI = 'sqlite:///phishing_detection.db'

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    # Use MySQL for production
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:@localhost/phishing_detection'

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
