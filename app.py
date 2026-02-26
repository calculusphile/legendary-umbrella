import os
import sys
from flask import Flask
from flask_login import LoginManager
from flask_wtf import CSRFProtect
from config import Config
from models import db, User


def create_app():
    # When frozen by PyInstaller, templates/static live inside _MEIPASS
    if getattr(sys, "frozen", False):
        bundle_dir = sys._MEIPASS
        app = Flask(
            __name__,
            template_folder=os.path.join(bundle_dir, "templates"),
            static_folder=os.path.join(bundle_dir, "static"),
        )
    else:
        app = Flask(__name__)

    app.config.from_object(Config)

    # Init extensions
    db.init_app(app)
    CSRFProtect(app)

    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "info"

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register blueprints
    from auth import auth_bp
    from routes import main_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)

    # Create directories and tables
    with app.app_context():
        # Ensure instance & uploads dirs exist next to the exe (or project root in dev)
        if getattr(sys, "frozen", False):
            app_dir = os.path.dirname(sys.executable)
        else:
            app_dir = os.path.dirname(__file__)
        os.makedirs(os.path.join(app_dir, "instance"), exist_ok=True)
        os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
        db.create_all()

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5000)
