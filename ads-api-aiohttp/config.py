import os

class Config:
    DATABASE_URL = os.environ.get('DATABASE_URL') or 'sqlite:///ads.db'
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-prod'
