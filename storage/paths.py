import os

# project root = parent of this file's folder
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
SAVES_DIR = os.path.join(BASE_DIR, "saves")
SAVE_DIR_TOURNAMENTS = os.path.join(SAVES_DIR, "tournaments")
SAVE_DIR_ARCHIVE = os.path.join(SAVES_DIR, "archive")

PLAYER_FILE = os.path.join(BASE_DIR, "players.json")

# ensure dirs
os.makedirs(SAVE_DIR_TOURNAMENTS, exist_ok=True)
os.makedirs(SAVE_DIR_ARCHIVE, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)
