import os
import sys

# When running inside a PyInstaller bundle, _MEIPASS points to the temp
# folder with extracted resources.  For the *database* and *uploads* we
# always write next to the executable (or the project root in dev),
# never inside the temp folder.
if getattr(sys, "frozen", False):
    # Running as compiled exe
    _bundle_dir = sys._MEIPASS                            # read-only assets
    _app_dir = os.path.dirname(sys.executable)            # writable location
else:
    _bundle_dir = os.path.abspath(os.path.dirname(__file__))
    _app_dir = _bundle_dir

basedir = _bundle_dir


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or "dev-secret-key-change-in-production"
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL"
    ) or "sqlite:///" + os.path.join(_app_dir, "instance", "attendance.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join(_app_dir, "static", "uploads")
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max upload
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "pdf"}
    DEFAULT_BENCHMARK = 80  # Default attendance benchmark percentage
