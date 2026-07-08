"""
Central SQLAlchemy instance shared across all models and the app factory.
Keeping this separate avoids circular imports between app.py and models/*.py
"""
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
