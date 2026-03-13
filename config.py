import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'habitforge-secret-change-in-production')
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        'postgresql://postgres:darshan0606@localhost:5432/habitforge'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join('app', 'static', 'uploads', 'proofs')
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024
    BABEL_DEFAULT_LOCALE = 'en'
    LANGUAGES = ['en', 'hi']