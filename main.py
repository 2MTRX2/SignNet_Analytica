# main.py
import os
from app.app import *  # Importiert alle Routen und Layouts
from nicegui import ui

if __name__ in {"__main__", "__mp_main__"}:
    ui.run(
        title="SignNet Analytica",
        favicon="🌐",
        storage_secret="...",
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 8080)),
    )
