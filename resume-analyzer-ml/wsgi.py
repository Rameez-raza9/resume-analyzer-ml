"""
wsgi.py — Gunicorn / production WSGI entry point.

Render and Docker use:
    gunicorn wsgi:app
"""

from app import create_app

app = create_app()
