
W, H = (1024, 768)



GRID = 16
DISPLAY_GRID = GRID + 2
PAD = 16
TICK_MS = 1  # vitesse
SNAKE_INFO_ITEM_NUMBER_BY_LINE = 3
RIGHT_INFO_NUMBER = 12





BG = "#0b1220"
SNAKE_COLOR = "#2b6cb0"
SNAKE_HEAD_COLOR = "#1e4e8c"
GREEN_APPLE = "#22c55e"
RED_APPLE = "#ef4444"
GRID_LINE = "#1f2a44"
TEXT = "#e5e7eb"

HEATMAP_MAX = 25  # range "initiale" fixe (au-delà → saturation)
HEATMAP_STOPS = [
    BG,         # froid
    "#1d4ed8",   # bleu
    "#22c55e",   # vert
    "#eab308",   # jaune
    "#ef4444",   # chaud
]

DIRS = {
    "Up": (0, -1),
    "Down": (0, 1),
    "Left": (-1, 0),
    "Right": (1, 0),
}
OPPOSITE = {
    "Up": "Down",
    "Down": "Up",
    "Left": "Right",
    "Right": "Left",
}
