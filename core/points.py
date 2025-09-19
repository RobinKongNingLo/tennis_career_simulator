ROUND_LABELS = [
    "First Round",      # 64
    "Second Round",     # 32
    "Third Round",      # 16
    "Quarterfinals",    # 8
    "Semifinals",       # 4
    "Final"             # 2
]

ATP1000_POINTS = {
    "First Round": 10,
    "Second Round": 45,
    "Third Round": 90,
    "Quarterfinals": 180,
    "Semifinals": 360,
    "Final": 600,
    "Winner": 1000
}

class PointsPolicy:
    def __init__(self, table=None, labels=None):
        self.table = table or ATP1000_POINTS
        self.labels = labels or ROUND_LABELS

    def round_label(self, r_idx: int):
        return self.labels[r_idx] if r_idx < len(self.labels) else f"Round {r_idx+1}"

    def for_round(self, label: str) -> int:
        return self.table.get(label, 0)

    def winner_points(self) -> int:
        return self.table["Winner"]
