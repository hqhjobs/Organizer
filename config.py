from pathlib import Path


# ============================================================
# APPLICATION DIRECTORY
# ============================================================

APP_DIR = Path(__file__).resolve().parent


# ============================================================
# DATA DIRECTORY
# ============================================================

DATA_DIR = APP_DIR / "data"

DB_PATH = DATA_DIR / "organizer.db"


# Create the data folder automatically
DATA_DIR.mkdir(
    parents=True,
    exist_ok=True
)