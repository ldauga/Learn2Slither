from __future__ import annotations

import random
from collections import deque
from dataclasses import dataclass
from typing import Deque, List, Optional, Set, Tuple

from globals import GRID, DIRS, OPPOSITE

Pos = Tuple[int, int]
Vision = List[List[Optional[str]]]


ACTION_MAP = {
    "UP": "Up",
    "DOWN": "Down",
    "LEFT": "Left",
    "RIGHT": "Right",
}


@dataclass
class StepInfo:
    length: int
    green_eaten: int
    red_eaten: int
    reason: Optional[str] = None


class SnakeEnv:
    def __init__(self, seed: Optional[int] = None):
        self.rng = random.Random(seed)
        self.alive = True

        self.snake: Deque[Pos] = deque()
        self.dir_name: str = "Right"

        self.green_apples: Set[Pos] = set()
        self.red_apple: Optional[Pos] = None

        self.green_apples_eaten = 0
        self.red_apples_eaten = 0

        self.vision: Vision = []
        self.heat: List[List[int]] = [[0 for _ in range(GRID)] for _ in range(GRID)]

        self.reset()

    def reset(self) -> Vision:
        self.alive = True
        self.green_apples_eaten = 0
        self.red_apples_eaten = 0

        self.snake, self.dir_name = self._random_snake(length=3)

        self.green_apples = set()
        self.red_apple = None

        self._spawn_green_apple()
        self._spawn_green_apple()
        self._spawn_red_apple()

        self.heat = [[0 for _ in range(GRID)] for _ in range(GRID)]
        hx, hy = self.snake[0]
        self.heat[hy][hx] += 1

        self._update_vision()
        return self.vision

    def step(self, action: str) -> tuple[Vision, float, bool, StepInfo]:
        if not self.alive:
            return self.vision, 0.0, True, StepInfo(len(self.snake), self.green_apples_eaten, self.red_apples_eaten, "already_done")

        a = ACTION_MAP.get(action, action)

        if a in DIRS and OPPOSITE.get(a) != self.dir_name:
            self.dir_name = a

        dx, dy = DIRS[self.dir_name]
        hx, hy = self.snake[0]
        nx, ny = hx + dx, hy + dy
        new_head = (nx, ny)

        # small time penalty by default
        reward = -0.1
        reason = None

        # wall collision
        if nx < 0 or nx >= GRID or ny < 0 or ny >= GRID:
            self.alive = False
            reason = "wall"
            self._update_vision()
            return self.vision, -100.0, True, StepInfo(len(self.snake), self.green_apples_eaten, self.red_apples_eaten, reason)

        # self collision
        if new_head in self.snake:
            self.alive = False
            reason = "self"
            self._update_vision()
            return self.vision, -100.0, True, StepInfo(len(self.snake), self.green_apples_eaten, self.red_apples_eaten, reason)

        ate_green = new_head in self.green_apples
        ate_red = (self.red_apple is not None and new_head == self.red_apple)

        self.snake.appendleft(new_head)

        # heatmap increments on head arrival
        self.heat[ny][nx] += 1

        if ate_green:
            self.green_apples.remove(new_head)
            self._spawn_green_apple()
            self.green_apples_eaten += 1
            reward = +1000.0
        else:
            self.snake.pop()

        if ate_red:
            self.red_apple = None
            self.red_apples_eaten += 1
            if self.snake:
                self.snake.pop()
            self._spawn_red_apple()
            reward = -10.0

        if len(self.snake) == 0:
            self.alive = False
            reason = "length0"
            self._update_vision()
            return self.vision, -100.0, True, StepInfo(0, self.green_apples_eaten, self.red_apples_eaten, reason)

        self._update_vision()
        return self.vision, reward, False, StepInfo(len(self.snake), self.green_apples_eaten, self.red_apples_eaten, None)

    # ---------- internal helpers ----------

    def _random_snake(self, length: int) -> tuple[Deque[Pos], str]:
        while True:
            dir_name = self.rng.choice(list(DIRS.keys()))
            dx, dy = DIRS[dir_name]
            back_dx, back_dy = -dx, -dy

            hx_min, hx_max = 0, GRID - 1
            hy_min, hy_max = 0, GRID - 1

            if back_dx == 1:
                hx_max = GRID - length
            elif back_dx == -1:
                hx_min = length - 1
            if back_dy == 1:
                hy_max = GRID - length
            elif back_dy == -1:
                hy_min = length - 1

            if hx_min > hx_max or hy_min > hy_max:
                continue

            hx = self.rng.randint(hx_min, hx_max)
            hy = self.rng.randint(hy_min, hy_max)
            cells = [(hx + i * back_dx, hy + i * back_dy) for i in range(length)]
            if all(0 <= x < GRID and 0 <= y < GRID for x, y in cells):
                return deque(cells), dir_name

    def _empty_cells(self) -> list[Pos]:
        occupied = set(self.snake) | set(self.green_apples)
        if self.red_apple is not None:
            occupied.add(self.red_apple)
        return [(x, y) for y in range(GRID) for x in range(GRID) if (x, y) not in occupied]

    def _spawn_green_apple(self):
        empties = self._empty_cells()
        if empties:
            self.green_apples.add(self.rng.choice(empties))

    def _spawn_red_apple(self):
        empties = self._empty_cells()
        if empties:
            self.red_apple = self.rng.choice(empties)

    def _update_vision(self):
        size = GRID + 2
        v: Vision = [[None] * size for _ in range(size)]
        if not self.snake:
            self.vision = v
            return

        hx, hy = self.snake[0]
        body = set(list(self.snake)[1:])

        # head
        v[hy + 1][hx + 1] = "H"

        # 4 rays
        for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
            x, y = hx, hy
            while True:
                x += dx
                y += dy

                if x < 0 or x >= GRID or y < 0 or y >= GRID:
                    v[y + 1][x + 1] = "W"
                    break

                if (x, y) in body:
                    cell = "S"
                elif (x, y) in self.green_apples:
                    cell = "G"
                elif self.red_apple is not None and (x, y) == self.red_apple:
                    cell = "R"
                else:
                    cell = "0"

                v[y + 1][x + 1] = cell

        self.vision = v
