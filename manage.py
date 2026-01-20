"""Management script for Flask-Migrate commands."""
import os
from app import create_app
from app.config import DevelopmentConfig

# Create the Flask app instance
app = create_app(DevelopmentConfig)

if __name__ == "__main__":
    # This allows running flask commands from the command line
    # Usage: python manage.py
    pass
