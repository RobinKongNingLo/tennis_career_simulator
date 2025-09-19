from .points import PointsPolicy
from .draw import create_draw_random
from .match_engine import RandomEngine

class Tournament:
    def __init__(self, name, players, matches_per_page=8, policy: PointsPolicy=None, engine: RandomEngine=None):
        self.name = name
        self.players = list(players)
        self.matches_per_page = matches_per_page

        self.policy = policy or PointsPolicy()
        self.engine = engine or RandomEngine()

        self.rounds = []             # list[ list[ (p1, p2, winner) ] ]
        self.active_round = 0
        self.view_round = 0
        self.view_page = 0

        self.you_alive = True
        self.winner = None
        self.my_match_index = None
        self.pre_simulated = False

        self.week_points = {p.name: 0 for p in self.players}
        self.points_awarded = False

        self.create_draw()
        self._locate_you_in_round(self.active_round)

    # ---------- Serialization ----------
    def to_dict(self):
        serial_rounds = []
        for rnd in self.rounds:
            serial_rounds.append([
                {"p1": p1.name, "p2": p2.name, "winner": (w.name if w else None)}
                for (p1, p2, w) in rnd
            ])
        return {
            "name": self.name,
            "matches_per_page": self.matches_per_page,
            "rounds": serial_rounds,
            "active_round": self.active_round,
            "view_round": self.view_round,
            "view_page": self.view_page,
            "you_alive": self.you_alive,
            "winner": (self.winner.name if self.winner else None),
            "pre_simulated": self.pre_simulated,
            "week_points": self.week_points,
            "points_awarded": self.points_awarded
        }

    @classmethod
    def from_dict(cls, data, players_by_name, policy: PointsPolicy=None, engine: RandomEngine=None):
        t = cls(data["name"], list(players_by_name.values()), data.get("matches_per_page", 8), policy, engine)
        t.rounds = []
        for rnd in data["rounds"]:
            rebuilt = []
            for m in rnd:
                p1 = players_by_name[m["p1"]]
                p2 = players_by_name[m["p2"]]
                w = players_by_name[m["winner"]] if m["winner"] else None
                rebuilt.append((p1, p2, w))
            t.rounds.append(rebuilt)
        t.active_round = data["active_round"]
        t.view_round = data["view_round"]
        t.view_page = data["view_page"]
        t.you_alive = data["you_alive"]
        t.winner = players_by_name[data["winner"]] if data["winner"] else None
        t.pre_simulated = data["pre_simulated"]
        t.week_points = {name: data["week_points"].get(name, 0) for name in players_by_name.keys()}
        t.points_awarded = data.get("points_awarded", False)
        t._locate_you_in_round(t.active_round)
        return t

    # ---------- Core logic ----------
    def create_draw(self):
        self.rounds.append(create_draw_random(self.players))

    def _locate_you_in_round(self, round_idx):
        self.my_match_index = None
        if not self.you_alive:
            return
        for i, (p1, p2, _) in enumerate(self.rounds[round_idx]):
            if "You" in p1.name or "You" in p2.name:
                self.my_match_index = i
                return

    def simulate_match(self, p1, p2):
        return self.engine.choose_winner(p1, p2)

    def simulate_until_my_match(self):
        if self.my_match_index is None:
            return
        matches = self.rounds[self.active_round]
        for i, (p1, p2, w) in enumerate(matches):
            if i < self.my_match_index and w is None:
                matches[i] = (p1, p2, self.simulate_match(p1, p2))
        self.pre_simulated = True

    def play_my_match(self, input_fn=input, print_fn=print):
        matches = self.rounds[self.active_round]
        p1, p2, _ = matches[self.my_match_index]
        print_fn(f"\nYour match: {p1.name} vs {p2.name}")
        while True:
            res = input_fn("Enter W (win) or L (lose): ").strip().upper()
            if res in ("W", "L"):
                break
            print_fn("Invalid input. Please type W or L.")
        if res == "W":
            winner = p1 if "You" in p1.name else p2
        else:
            winner = p1 if "You" not in p1.name else p2
            self.you_alive = False
        matches[self.my_match_index] = (p1, p2, winner)

    def simulate_rest_of_active_round(self):
        matches = self.rounds[self.active_round]
        for i, (p1, p2, w) in enumerate(matches):
            if w is None:
                matches[i] = (p1, p2, self.simulate_match(p1, p2))

    def advance_active_round(self):
        winners = [w for (_, _, w) in self.rounds[self.active_round]]
        if len(winners) == 1:
            self.winner = winners[0]
            return False
        next_matches = [(winners[i], winners[i+1], None)
                        for i in range(0, len(winners), 2)]
        self.rounds.append(next_matches)
        self.active_round += 1
        self.pre_simulated = False
        self._locate_you_in_round(self.active_round)
        return True

    def auto_finish_to_champion(self):
        self.simulate_rest_of_active_round()
        while self.advance_active_round():
            matches = self.rounds[self.active_round]
            for i, (p1, p2, w) in enumerate(matches):
                if w is None:
                    matches[i] = (p1, p2, self.simulate_match(p1, p2))

    def tally_week_points(self):
        from .points import ROUND_LABELS
        for r_idx, matches in enumerate(self.rounds):
            round_name = self.policy.round_label(r_idx)
            pts = self.policy.for_round(round_name)
            for p1, p2, w in matches:
                loser = p1 if w == p2 else p2
                if loser and pts:
                    self.week_points[loser.name] = self.week_points.get(loser.name, 0) + pts
        if self.winner:
            self.week_points[self.winner.name] = self.week_points.get(self.winner.name, 0) + self.policy.winner_points()

    def award_to_players(self):
        if self.winner is None or self.points_awarded:
            return
        self.tally_week_points()
        for p in self.players:
            p.add_week_points(self.week_points.get(p.name, 0))
        self.points_awarded = True
