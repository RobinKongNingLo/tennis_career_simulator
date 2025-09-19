import json
import os
import shutil
from core.models import Player
from core.tournament import Tournament
from core.points import PointsPolicy
from core.match_engine import RandomEngine
from .paths import PLAYER_FILE, SAVE_DIR_TOURNAMENTS, SAVE_DIR_ARCHIVE

class PlayerRepo:
    @staticmethod
    def load_players():
        try:
            with open(PLAYER_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            players = []
            for row in data.get("players", []):
                players.append(Player(row["name"], row.get("points_52w")))
            return players
        except FileNotFoundError:
            return []

    @staticmethod
    def save_players(players):
        data = {"players": [{"name": p.name, "points_52w": list(p.points_52w)} for p in players]}
        with open(PLAYER_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

class TournamentRepo:
    @staticmethod
    def save_tournament(t: Tournament, filename: str):
        path = os.path.join(SAVE_DIR_TOURNAMENTS, filename)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(t.to_dict(), f, indent=2, ensure_ascii=False)

    @staticmethod
    def load_tournament(players, filename: str, policy: PointsPolicy=None, engine: RandomEngine=None):
        path = os.path.join(SAVE_DIR_TOURNAMENTS, filename)
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            return None
        players_by_name = {p.name: p for p in players}
        # auto-create missing players in save
        for rnd in data["rounds"]:
            for m in rnd:
                for nm in [m["p1"], m["p2"]] + ([m["winner"]] if m["winner"] else []):
                    if nm and nm not in players_by_name:
                        players_by_name[nm] = Player(nm)
        for nm in list(data.get("week_points", {}).keys()):
            if nm not in players_by_name:
                players_by_name[nm] = Player(nm)
        return Tournament.from_dict(data, players_by_name, policy, engine)

    @staticmethod
    def archive_tournament(filename: str):
        src = os.path.join(SAVE_DIR_TOURNAMENTS, filename)
        if os.path.exists(src):
            dst = os.path.join(SAVE_DIR_ARCHIVE, filename)
            shutil.move(src, dst)
