"""
Umbrella — Desktop GUI Launcher
Runs the Flask app inside a native desktop window using flaskwebgui.
Opens a frameless Chrome/Edge app window — no browser tabs, feels like a real app.
"""

from flaskwebgui import FlaskUI
from app import create_app

flask_app = create_app()


def main():
    FlaskUI(
        app=flask_app,
        server="flask",
        width=1280,
        height=800,
        port=5000,
    ).run()


if __name__ == "__main__":
    main()
