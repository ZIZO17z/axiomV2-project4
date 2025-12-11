import pygame

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
SIDEBAR_WIDTH = 300

FPS = 60
K_COULOMB = 9000000000
METERS_PER_PIXEL = 0.01

FONT_MAIN = "Segoe UI"
FONT_MONO = "Consolas"



class Theme:
    def __init__(self, name, bg, panel, border, accent, text, pos, neg, grid, material):
        self.name = name
        self.bg = bg
        self.panel = panel
        self.border = border
        self.accent = accent
        self.text = text
        self.pos = pos 
        self.neg = neg
        self.grid = grid
        self.material = material




THEMES = {
    "Dark Lab": Theme(
        "Dark Lab",
        (12, 12, 16),
        (22, 24, 30),
        (50, 55, 65),
        (0, 190, 255),
        (245, 245, 245),
        (255, 80, 80),
        (80, 130, 255),
        (35, 40, 50),
        (150, 150, 150)
    ),
    "Blueprint": Theme(
        "Blueprint",
        (20, 40, 85),
        (30, 60, 115),
        (100, 160, 210),
        (255, 255, 255),
        (255, 255, 255),
        (255, 120, 120),
        (120, 220, 255),
        (40, 75, 140),
        (200, 200, 200)
    ),
    "Matrix": Theme(
        "Matrix",
        (0, 10, 0),
        (0, 30, 0),
        (0, 100, 0),
        (0, 255, 0),
        (200, 255, 200),
        (255, 50, 50),
        (50, 100, 255),
        (0, 50, 0),
        (100, 255, 100)
    )
}

current_theme = THEMES["Dark Lab"]


def set_theme(name):
    global current_theme
    if name in THEMES:
        current_theme = THEMES[name]


def get_theme():
    return current_theme