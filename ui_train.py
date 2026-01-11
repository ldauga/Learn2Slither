from __future__ import annotations

import tkinter as tk
from typing import Callable, Optional, Tuple

from globals import (
    W, H, PAD, GRID, DISPLAY_GRID, TICK_MS,
    BG, TEXT, GRID_LINE,
    SNAKE_COLOR, SNAKE_HEAD_COLOR,
    GREEN_APPLE, RED_APPLE,
    HEATMAP_MAX, HEATMAP_STOPS,
    SNAKE_INFO_ITEM_NUMBER_BY_LINE, RIGHT_INFO_NUMBER,
)

from env import SnakeEnv
from agent_qtable import QTableAgent


class TrainUI:
    def __init__(self, root: tk.Tk, total_sessions: int = 1000, dontlearn: bool = False):
        self.root = root
        root.title("Learn2Slither")
        root.resizable(False, False)

        self.canvas = tk.Canvas(root, width=W, height=H, bg=BG, highlightthickness=0)
        self.canvas.pack()

        self.env = SnakeEnv()
        self.agent = QTableAgent()

        self.total_sessions = total_sessions
        self.session = 1
        self.steps_in_episode = 0
        self.best_len = 0
        self.best_steps = 0
        self.last_reward = 0.0
        self.episode_return = 0.0

        self.dontlearn = dontlearn

        self.snake_vision = False
        self.heatmap_vision = False

        self.running = True
        self.step_by_step = False

        self.after_id: Optional[str] = None

        self.draw()
        self._schedule_if_running()

        self.root.bind("<space>", lambda _e: self.toggle_running())
        self.root.bind("<Return>", lambda _e: self.next_step())
        self.root.bind("r", lambda _e: self.reset_training())

    def toggle_snake_vision(self):
        self.snake_vision = not self.snake_vision
        if self.snake_vision:
            self.heatmap_vision = False
        self.draw()

    def toggle_heatmap_vision(self):
        self.heatmap_vision = not self.heatmap_vision
        if self.heatmap_vision:
            self.snake_vision = False
        self.draw()

    def toggle_running(self):
        self.running = not self.running
        if self.running:
            self.step_by_step = False
            self._schedule_if_running()
        else:
            self._cancel_schedule()
        self.draw()

    def toggle_step_by_step(self):
        self.step_by_step = not self.step_by_step
        if self.step_by_step:
            self.running = False
            self._cancel_schedule()
        self.draw()

    def next_step(self):
        self._one_step()
        self.draw()

    def reset_training(self):
        self._cancel_schedule()
        self.env.reset()
        self.session = 1
        self.steps_in_episode = 0
        self.best_len = 0
        self.best_steps = 0
        self.last_reward = 0.0
        self.episode_return = 0.0
        self.draw()
        self._schedule_if_running()

    def _cancel_schedule(self):
        if self.after_id is not None:
            try:
                self.root.after_cancel(self.after_id)
            except Exception:
                pass
            self.after_id = None

    def _schedule_if_running(self):
        if self.running and (self.after_id is None):
            self.after_id = self.root.after(TICK_MS, self._tick)

    def _tick(self):
        self.after_id = None
        if self.running:
            self._one_step()
            self.draw()
            self._schedule_if_running()

    def _one_step(self):
        if self.session > self.total_sessions:
            self.running = False
            return

        vision = self.env.vision
        action = self.agent.act(vision, greedy=self.dontlearn)

        next_vision, reward, done, info = self.env.step(action)

        self.last_reward = reward
        self.episode_return += reward
        self.steps_in_episode += 1

        if not self.dontlearn:
            self.agent.learn(vision, action, reward, next_vision, done)

        self.best_len = max(self.best_len, info.length)
        self.best_steps = max(self.best_steps, self.steps_in_episode)

        if done:
            if not self.dontlearn:
                self.agent.end_episode()

            self.session += 1
            self.steps_in_episode = 0
            self.episode_return = 0.0
            if self.session <= self.total_sessions:
                self.env.reset()

    def _hex_to_rgb(self, hx: str):
        hx = hx.lstrip("#")
        if len(hx) != 6:
            return (15, 23, 42)
        return tuple(int(hx[i:i + 2], 16) for i in (0, 2, 4))

    def _rgb_to_hex(self, rgb):
        return "#{:02x}{:02x}{:02x}".format(*rgb)

    def _lerp(self, a: int, b: int, t: float) -> int:
        return int(a + (b - a) * t)

    def heat_color(self, value: int) -> str:
        v = min(max(value, 0), HEATMAP_MAX)
        t = 0.0 if HEATMAP_MAX <= 0 else (v / HEATMAP_MAX)

        n = len(HEATMAP_STOPS)
        if n <= 1:
            return HEATMAP_STOPS[0] if n == 1 else BG

        p = t * (n - 1)
        i = int(p)
        if i >= n - 1:
            return HEATMAP_STOPS[-1]

        f = p - i
        c1 = self._hex_to_rgb(HEATMAP_STOPS[i])
        c2 = self._hex_to_rgb(HEATMAP_STOPS[i + 1])

        r = self._lerp(c1[0], c2[0], f)
        g = self._lerp(c1[1], c2[1], f)
        b = self._lerp(c1[2], c2[2], f)
        return self._rgb_to_hex((r, g, b))

    def draw_cell(self, x: int, y: int, cell_size: float, color: str, inset: float = 0.0):
        ox, oy = PAD, PAD
        x1 = ox + x * cell_size + inset
        y1 = oy + y * cell_size + inset
        x2 = ox + (x + 1) * cell_size - inset
        y2 = oy + (y + 1) * cell_size - inset
        self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="")

    def draw_card(self, x: float, y: float, w: float, h: float, title: str, value: str):
        pad = 10
        bg = "#0f172a"
        border = GRID_LINE
        title_color = "#9ca3af"

        self.canvas.create_rectangle(x + 4, y + 4, x + w - 4, y + h - 4, fill=bg, outline=border, width=2)
        self.canvas.create_text(x + pad, y + pad, anchor="nw", fill=title_color, font=("Segoe UI", 11), text=title)
        self.canvas.create_text(x + w / 2, y + h / 2 + 6, anchor="center", fill=TEXT, font=("Segoe UI", 18, "bold"), text=value)

    def draw_right_toggle(self, x, y, w, h, title: str, value: bool, toggle_fn: Callable[[], None]):
        pad = 12
        bg = "#0f172a"
        border = GRID_LINE
        title_color = "#9ca3af"

        tag = f"toggle_{title}_{int(x)}_{int(y)}"

        self.canvas.create_rectangle(x + 4, y + 4, x + w - 4, y + h - 4, fill=bg, outline=border, width=2, tags=(tag,))
        self.canvas.create_text(x + pad, y + pad, anchor="nw", fill=title_color, font=("Segoe UI", 11), text=title, tags=(tag,))

        sq = min(26, h - pad * 2)
        sq_x2 = x + w - pad
        sq_x1 = sq_x2 - sq
        sq_y1 = y + (h - sq) / 2
        sq_y2 = sq_y1 + sq

        self.canvas.create_rectangle(
            sq_x1, sq_y1, sq_x2, sq_y2,
            fill=("#22c55e" if value else "#ef4444"),
            outline="", tags=(tag,)
        )

        def _on_click(_evt=None):
            toggle_fn()
            self.draw()
            if self.running:
                self._schedule_if_running()

        self.canvas.tag_bind(tag, "<Button-1>", _on_click)
        self.canvas.tag_bind(tag, "<Enter>", lambda _e: self.canvas.configure(cursor="hand2"))
        self.canvas.tag_bind(tag, "<Leave>", lambda _e: self.canvas.configure(cursor=""))

    def draw_right_button(self, x, y, w, h, title: str, on_click: Callable[[], None], enabled: bool = True):
        pad = 12
        bg = "#0f172a"
        border = GRID_LINE
        tag = f"btn_{title}_{int(x)}_{int(y)}"

        self.canvas.create_rectangle(x + 4, y + 4, x + w - 4, y + h - 4, fill=bg, outline=border, width=2, tags=(tag,))
        self.canvas.create_text(x + w / 2, y + h / 2, anchor="center", fill=(TEXT if enabled else "#6b7280"),
                                font=("Segoe UI", 13, "bold"), text=title, tags=(tag,))

        if not enabled:
            return

        def _on_click(_evt=None):
            on_click()
            self.draw()

        self.canvas.tag_bind(tag, "<Button-1>", _on_click)
        self.canvas.tag_bind(tag, "<Enter>", lambda _e: self.canvas.configure(cursor="hand2"))
        self.canvas.tag_bind(tag, "<Leave>", lambda _e: self.canvas.configure(cursor=""))

    def draw_board(self):
        x_start, x_end = (PAD, W / 2 - PAD)
        cell_size = (x_end - x_start) / DISPLAY_GRID

        if (not self.snake_vision) and (not self.heatmap_vision):
            ox, oy = PAD, PAD
            for y in range(DISPLAY_GRID + 1):
                ypix = oy + y * cell_size
                self.canvas.create_line(ox, ypix, ox + DISPLAY_GRID * cell_size, ypix, fill=GRID_LINE)
            for x in range(DISPLAY_GRID + 1):
                xpix = ox + x * cell_size
                self.canvas.create_line(xpix, oy, xpix, oy + DISPLAY_GRID * cell_size, fill=GRID_LINE)

            for (x, y) in self.env.green_apples:
                self.draw_cell(x + 1, y + 1, cell_size, GREEN_APPLE, inset=cell_size / 4)

            if self.env.red_apple is not None:
                rx, ry = self.env.red_apple
                self.draw_cell(rx + 1, ry + 1, cell_size, RED_APPLE, inset=cell_size / 4)

            for i, (x, y) in enumerate(self.env.snake):
                color = SNAKE_HEAD_COLOR if i == 0 else SNAKE_COLOR
                self.draw_cell(x + 1, y + 1, cell_size, color, inset=cell_size / 6)

            for i in range(DISPLAY_GRID):
                self.draw_cell(i, 0, cell_size, "#000000")
                self.draw_cell(i, DISPLAY_GRID - 1, cell_size, "#000000")
                self.draw_cell(0, i, cell_size, "#000000")
                self.draw_cell(DISPLAY_GRID - 1, i, cell_size, "#000000")

        elif self.snake_vision:
            for y, row in enumerate(self.env.vision):
                for x, char in enumerate(row):
                    if not char:
                        continue
                    if char == "W":
                        self.draw_cell(x, y, cell_size, "#000000")
                    elif char == "H":
                        self.draw_cell(x, y, cell_size, SNAKE_HEAD_COLOR, inset=cell_size / 6)
                    elif char == "S":
                        self.draw_cell(x, y, cell_size, SNAKE_COLOR, inset=cell_size / 6)
                    elif char == "G":
                        self.draw_cell(x, y, cell_size, GREEN_APPLE, inset=cell_size / 6)
                    elif char == "R":
                        self.draw_cell(x, y, cell_size, RED_APPLE, inset=cell_size / 6)

        else:
            for yy in range(GRID):
                for xx in range(GRID):
                    v = self.env.heat[yy][xx]
                    self.draw_cell(xx + 1, yy + 1, cell_size, self.heat_color(v), inset=0)

            for i in range(DISPLAY_GRID):
                self.draw_cell(i, 0, cell_size, "#000000")
                self.draw_cell(i, DISPLAY_GRID - 1, cell_size, "#000000")
                self.draw_cell(0, i, cell_size, "#000000")
                self.draw_cell(DISPLAY_GRID - 1, i, cell_size, "#000000")

            for (x, y) in self.env.green_apples:
                self.draw_cell(x + 1, y + 1, cell_size, GREEN_APPLE, inset=cell_size / 4)
            if self.env.red_apple is not None:
                rx, ry = self.env.red_apple
                self.draw_cell(rx + 1, ry + 1, cell_size, RED_APPLE, inset=cell_size / 4)
            for i, (x, y) in enumerate(self.env.snake):
                color = SNAKE_HEAD_COLOR if i == 0 else SNAKE_COLOR
                self.draw_cell(x + 1, y + 1, cell_size, color, inset=cell_size / 6)

        info_y_start = PAD * 2 + DISPLAY_GRID * cell_size
        info_y_end = H - PAD
        item_w = (x_end - x_start) / SNAKE_INFO_ITEM_NUMBER_BY_LINE
        item_h = (info_y_end - info_y_start) / 2

        self.draw_card(x_start + item_w * 0, info_y_start + item_h * 0, item_w, item_h, "Length", str(len(self.env.snake)))
        self.draw_card(x_start + item_w * 1, info_y_start + item_h * 0, item_w, item_h, "Green", str(self.env.green_apples_eaten))
        self.draw_card(x_start + item_w * 2, info_y_start + item_h * 0, item_w, item_h, "Red", str(self.env.red_apples_eaten))

        self.draw_card(x_start + item_w * 0, info_y_start + item_h * 1, item_w, item_h, "Episode", f"{self.session}/{self.total_sessions}")
        self.draw_card(x_start + item_w * 1, info_y_start + item_h * 1, item_w, item_h, "Epsilon", f"{self.agent.epsilon:.3f}")
        self.draw_card(x_start + item_w * 2, info_y_start + item_h * 1, item_w, item_h, "Last reward", f"{self.last_reward:.2f}")

    def draw_right_menu(self):
        x_start, x_end = (W / 2 + PAD, W - PAD)
        y_start, y_end = (PAD, H - PAD)

        w = (x_end - x_start)
        h = ((y_end - y_start) - ((RIGHT_INFO_NUMBER - 1) * PAD)) / RIGHT_INFO_NUMBER

        rows = []

        rows.append(("toggle", "Running", self.running, self.toggle_running))
        rows.append(("toggle", "Step-by-step", self.step_by_step, self.toggle_step_by_step))

        rows.append(("button", "Next Step", None, self.next_step))

        rows.append(("toggle", "Snake Vision", self.snake_vision, self.toggle_snake_vision))
        rows.append(("toggle", "Heat Map", self.heatmap_vision, self.toggle_heatmap_vision))

        rows.append(("card", "Steps in ep.", str(self.steps_in_episode), None))
        rows.append(("card", "Best length", str(self.best_len), None))
        rows.append(("card", "Best duration", str(self.best_steps), None))
        rows.append(("card", "DontLearn", "ON" if self.dontlearn else "OFF", None))
        rows.append(("button", "Reset Training", None, self.reset_training))

        while len(rows) < RIGHT_INFO_NUMBER:
            rows.append(("card", "", "", None))

        for idx in range(RIGHT_INFO_NUMBER):
            item_y = y_start + h * idx + idx * PAD
            kind, title, value, fn = rows[idx]

            if kind == "toggle":
                self.draw_right_toggle(x_start, item_y, w, h, title, bool(value), fn)
            elif kind == "button":
                enabled = True
                if title == "Next Step":
                    enabled = True
                self.draw_right_button(x_start, item_y, w, h, title, fn, enabled=enabled)
            else:
                if title.strip() == "":
                    continue
                self.draw_card(x_start, item_y, w, h, title, value)

    def draw(self):
        self.canvas.delete("all")
        self.draw_board()
        self.draw_right_menu()


def main():
    root = tk.Tk()
    TrainUI(root, total_sessions=1000, dontlearn=False)
    root.mainloop()


if __name__ == "__main__":
    main()
