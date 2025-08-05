#!/usr/bin/env python3
import os
import sys

# Add the project directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set production environment
os.environ['FLASK_ENV'] = 'production'

from src.main import app as application

if __name__ == "__main__":
    application.run(host='0.0.0.0', port=5000)

