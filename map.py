"""Dot-grid world map for the broadsheet: land is rasterised from hand-set
latitude/longitude spans, drawn as dots, with numbered pins for the panels.

Grid: 96 columns of longitude (-180..180), 48 rows of latitude (75..-55).
Spans are (row, col_start, col_end) inclusive, chosen from a world atlas
at this coarse resolution; at 3-4 px per dot the continents read clearly.
"""
from PIL import ImageDraw

COLS = 96
ROWS = 48
LAT_TOP = 75.0
LAT_BOT = -55.0
LON_LEFT = -180.0
LON_RIGHT = 180.0

# row -> list of (col_start, col_end) land spans, inclusive.
LAND = {
    1: [(29, 33), (60, 95)],
    2: [(3, 10), (12, 28), (29, 33), (58, 95)],
    3: [(3, 11), (13, 29), (42, 44), (49, 56), (59, 95)],
    4: [(4, 11), (13, 29), (42, 43), (48, 58), (60, 95)],
    5: [(5, 12), (14, 28), (46, 58), (62, 95)],
    6: [(6, 13), (14, 28), (46, 48), (48, 59), (62, 95)],
    7: [(8, 14), (14, 27), (45, 48), (48, 59), (64, 93)],
    8: [(9, 15), (15, 27), (45, 48), (48, 60), (66, 93)],
    9: [(10, 16), (15, 27), (46, 61), (68, 92)],
    10: [(10, 17), (16, 26), (46, 62), (70, 92)],
    11: [(11, 18), (17, 25), (46, 62), (72, 90), (83, 85)],
    12: [(11, 18), (18, 24), (44, 62), (73, 89), (83, 86)],
    13: [(11, 17), (19, 23), (44, 50), (52, 62), (74, 88), (83, 85)],
    14: [(11, 17), (19, 22), (44, 49), (53, 61), (75, 87), (84, 85)],
    15: [(11, 16), (20, 21), (42, 61), (76, 86), (84, 85)],
    16: [(12, 16), (20, 21), (42, 61), (77, 85)],
    17: [(13, 16), (42, 61), (67, 70), (78, 83)],
    18: [(14, 16), (42, 60), (67, 70), (78, 83)],
    19: [(15, 17), (43, 60), (68, 70), (74, 84)],
    20: [(43, 60), (68, 69), (75, 88)],
    21: [(44, 60), (68, 69)],
    22: [(44, 60), (80, 81)],
    23: [(26, 33), (45, 59), (80, 81)],
    24: [(25, 35), (45, 59), (80, 81)],
    25: [(25, 36), (46, 58)],
    26: [(26, 36), (46, 58)],
    27: [(26, 35), (47, 57)],
    28: [(27, 35), (47, 57), (83, 85)],
    29: [(27, 34), (48, 56), (83, 85)],
    30: [(28, 34), (48, 56), (83, 85)],
    31: [(28, 33), (48, 55)],
    32: [(28, 33), (49, 54), (59, 60), (79, 88)],
    33: [(29, 33), (49, 54), (59, 60), (78, 89)],
    34: [(29, 32), (50, 53), (59, 60), (78, 89)],
    35: [(30, 32), (50, 53), (59, 60), (79, 88)],
    36: [(30, 31), (59, 60), (79, 87)],
    37: [(30, 31), (80, 86)],
    38: [(31, 31), (81, 85)],
    39: [(31, 31)],
    40: [(31, 31), (93, 94)],
    41: [(31, 31), (93, 94)],
    42: [(93, 94)],
    43: [(93, 94)],
    44: [(94, 94)],
    45: [(94, 94)],
}


def latlon_to_grid(lat, lon):
    """Latitude/longitude -> (col, row) floats on the 96x48 grid."""
    col = (lon - LON_LEFT) / (LON_RIGHT - LON_LEFT) * COLS
    row = (LAT_TOP - lat) / (LAT_TOP - LAT_BOT) * ROWS
    return col, row


def draw_dot_map(d, x, y, w, h, dot_colour=(90, 100, 110),
                 sea_colour=None):
    """Draw the dotted world map inside box (x, y, w, h)."""
    if sea_colour is not None:
        d.rectangle([x, y, x + w, y + h], fill=sea_colour)
    cw, ch = w / COLS, h / ROWS
    r = max(1.0, min(cw, ch) * 0.32)
    for row, spans in LAND.items():
        cy = y + (row + 0.5) * ch
        for c0, c1 in spans:
            for c in range(c0, c1 + 1):
                cx = x + (c + 0.5) * cw
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=dot_colour)


def pin_xy(x, y, w, h, lat, lon):
    """Pixel centre of a lat/lon inside the map box."""
    col, row = latlon_to_grid(lat, lon)
    return x + (col + 0.5) / COLS * w, y + (row + 0.5) / ROWS * h


def draw_pin(d, px, py, n, font, radius=8):
    """Numbered red pin with white number."""
    d.ellipse([px - radius, py - radius, px + radius, py + radius],
              fill=(176, 30, 36), outline=(255, 255, 255), width=1)
    d.text((px, py), str(n), font=font, fill=(255, 255, 255), anchor="mm")
