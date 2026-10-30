"""Page-level learned, budget-constrained router.
Learns from a calibration run (fast/medium/heavy all executed): predicted extra evidence recovered G[u,l] and
predicted cost C[u,l] per page u and path l. Then solves  max sum G  s.t.  extra cost <= B  by greedy on the
concave hull of each page's (cost, gain) options (=the synopsis' formal problem  f: D -> C  under budget B)."""
import numpy as np
from sklearn.ensemble import RandomForestRegressor


class LearnedRouter:
    def __init__(self, seed=0):
        mk = lambda: RandomForestRegressor(n_estimators=300, min_samples_leaf=2, random_state=seed, n_jobs=1)
        self.gm, self.gh, self.cm, self.ch, self.cf = mk(), mk(), mk(), mk(), None

    def fit(self, X, G, S):
        """X features (n,F); G true gain vs fast (n,3); S measured seconds (n,3)"""
        self.gm.fit(X, G[:, 1]); self.gh.fit(X, G[:, 2])
        self.cm.fit(X, np.log(S[:, 1] + 1e-3)); self.ch.fit(X, np.log(S[:, 2] + 1e-3)); self.cf = S[:, 0].mean(); return self

    def predict(self, X):
        n = len(X); G = np.zeros((n, 3)); C = np.zeros((n, 3))
        G[:, 1] = np.maximum(self.gm.predict(X), 0); G[:, 2] = np.maximum(self.gh.predict(X), G[:, 1])
        C[:, 0] = self.cf; C[:, 1] = np.maximum(np.exp(self.cm.predict(X)) - 1e-3, self.cf); C[:, 2] = np.maximum(np.exp(self.ch.predict(X)) - 1e-3, C[:, 1])
        return G, C


def plan(G, C, budget, min_gain=0.1):
    """levels[u] in {0,1,2}; spends at most `budget` extra cost over the all-fast plan.
    min_gain: ignore upgrades whose predicted gain is below this many questions (regressor noise)."""
    n = len(G); edges = []
    for u in range(n):
        l = 0
        while l < 2:
            best = None
            for j in range(l + 1, 3):
                dG = G[u, j] - G[u, l]; dC = max(C[u, j] - C[u, l], 1e-9)
                if dG > min_gain and (best is None or dG / dC > best[0]): best = (dG / dC, j, dC)
            if best is None: break
            edges.append((best[0], u, l, best[1], best[2])); l = best[1]
    edges.sort(key=lambda e: -e[0]); level = [0] * n; spent = 0.0
    for _ in range(2):
        for s, u, l, j, dC in edges:
            if level[u] == l and spent + dC <= budget: level[u] = j; spent += dC
    return level


def plan_random(C, budget, rng):
    n = len(C); level = [0] * n; spent = 0.0
    for u in rng.permutation(n):
        for j in (2, 1):
            dC = C[u, j] - C[u, 0]
            if spent + dC <= budget: level[u] = j; spent += dC; break
    return level
