class doubtmeter:
    def __init__(self, names):
        self.scores = {n: 0 for n in names}
    def add_score(self, name, delta, reason=None):
        if name in self.scores:
            self.scores[name] += delta
    def scoreboard(self):
        return self.scores.copy()