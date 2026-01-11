from __future__ import annotations

import json
import random
from typing import Dict, List, Tuple

Action = str
State = Tuple

ACTIONS: List[Action] = ["UP", "DOWN", "LEFT", "RIGHT"]


def encode_state_from_vision(vision) -> State:
    """
    Uses ONLY what is visible:
    For each direction ray, take first non-'0' seen (W/S/G/R) and distance (capped).
    """
    hx = hy = None
    for y, row in enumerate(vision):
        for x, c in enumerate(row):
            if c == "H":
                hx, hy = x, y
                break
        if hx is not None:
            break

    if hx is None:
        return ("nohead",)

    dirs = [(0, -1), (0, 1), (-1, 0), (1, 0)]  # up, down, left, right
    out = []
    for dx, dy in dirs:
        x, y = hx, hy
        dist = 0
        first = "none"
        while True:
            x += dx
            y += dy
            dist += 1
            c = vision[y][x]
            if c is None:
                continue
            if c == "0":
                continue
            first = c  # W/S/G/R
            break
        out.append((first, min(dist, 12)))
    return tuple(out)


class QTableAgent:
    def __init__(
        self,
        alpha: float = 0.2,
        gamma: float = 0.95,
        epsilon: float = 1.0,
        epsilon_min: float = 0.05,
        epsilon_decay: float = 0.995,
        seed=None,
    ):
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.epsilon_min = epsilon_min
        self.epsilon_decay = epsilon_decay
        self.rng = random.Random(seed)
        self.q: Dict[str, Dict[Action, float]] = {}

    def _key(self, state: State) -> str:
        return json.dumps(state)

    def _ensure(self, sk: str):
        if sk not in self.q:
            self.q[sk] = {a: 0.0 for a in ACTIONS}

    def act(self, vision, greedy: bool = False) -> Action:
        s = encode_state_from_vision(vision)
        sk = self._key(s)
        self._ensure(sk)

        if (not greedy) and (self.rng.random() < self.epsilon):
            return self.rng.choice(ACTIONS)

        best = max(self.q[sk].values())
        best_actions = [a for a, v in self.q[sk].items() if v == best]
        return self.rng.choice(best_actions)

    def learn(self, vision, action: Action, reward: float, next_vision, done: bool):
        s = encode_state_from_vision(vision)
        ns = encode_state_from_vision(next_vision)
        sk = self._key(s)
        nsk = self._key(ns)

        self._ensure(sk)
        self._ensure(nsk)

        qsa = self.q[sk][action]
        target = reward if done else (reward + self.gamma * max(self.q[nsk].values()))
        self.q[sk][action] = qsa + self.alpha * (target - qsa)

    def end_episode(self):
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay
            if self.epsilon < self.epsilon_min:
                self.epsilon = self.epsilon_min

    def save(self, path: str):
        payload = {
            "alpha": self.alpha,
            "gamma": self.gamma,
            "epsilon": self.epsilon,
            "epsilon_min": self.epsilon_min,
            "epsilon_decay": self.epsilon_decay,
            "q": self.q,
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f)

    def load(self, path: str):
        with open(path, "r", encoding="utf-8") as f:
            payload = json.load(f)
        self.alpha = payload.get("alpha", self.alpha)
        self.gamma = payload.get("gamma", self.gamma)
        self.epsilon = payload.get("epsilon", self.epsilon)
        self.epsilon_min = payload.get("epsilon_min", self.epsilon_min)
        self.epsilon_decay = payload.get("epsilon_decay", self.epsilon_decay)
        self.q = payload.get("q", {})
