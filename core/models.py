from collections import deque

class Player:
    def __init__(self, name, points_52w=None):
        self.name = name
        if points_52w is None:
            self.points_52w = deque([0]*52, maxlen=52)
        else:
            dq = deque(points_52w, maxlen=52)
            while len(dq) < 52:
                dq.appendleft(0)
            self.points_52w = dq

    def add_week_points(self, pts: int):
        self.points_52w.append(pts)

    @property
    def current_points(self) -> int:
        return sum(self.points_52w)
