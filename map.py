"""Dotted world map for the broadsheet front page.

Draws a pale panel filled with a dot-grid world map (equirectangular
projection) and numbered red pins for the illustrated panels. The land
outlines below are coarse hand-drawn polygons in lon/lat space -- good
enough for a 325x150 dot map, and deliberately independent of any
shapefile or downloaded coastline data.
"""

# ---------------------------------------------------------------- land
# Each continent is a list of (lon, lat) vertices, roughly clockwise.
# Only the shapes a reader recognises at a glance are kept; small
# islands are merged into the nearest mainland outline.

NORTH_AMERICA = [
    (-168, 66), (-161, 58), (-153, 58), (-145, 60), (-135, 58),
    (-130, 54), (-125, 49), (-124, 42), (-120, 34), (-114, 29),
    (-110, 24), (-105, 20), (-97, 16), (-94, 17), (-91, 14),
    (-87, 13), (-83, 9), (-79, 9), (-81, 13), (-84, 16),
    (-87, 21), (-90, 21), (-91, 19), (-96, 19), (-97, 26),
    (-93, 30), (-89, 30), (-84, 30), (-81, 25), (-80, 32),
    (-76, 35), (-74, 40), (-70, 42), (-68, 44), (-65, 44),
    (-60, 46), (-55, 47), (-60, 52), (-64, 58), (-68, 58),
    (-72, 62), (-78, 62), (-85, 66), (-92, 66), (-95, 69),
    (-110, 68), (-125, 70), (-140, 70), (-155, 71), (-165, 68),
]

SOUTH_AMERICA = [
    (-79, 9), (-77, 7), (-75, 10), (-72, 12), (-68, 11),
    (-64, 10), (-61, 9), (-58, 8), (-54, 6), (-52, 5),
    (-50, 0), (-48, -2), (-44, -3), (-40, -5), (-35, -8),
    (-37, -11), (-39, -15), (-40, -20), (-41, -23), (-46, -26),
    (-48, -28), (-52, -32), (-57, -38), (-62, -41), (-65, -45),
    (-68, -50), (-69, -54), (-66, -55), (-70, -54), (-73, -50),
    (-73, -44), (-73, -37), (-71, -30), (-70, -23), (-70, -18),
    (-75, -15), (-78, -8), (-81, -5), (-80, -3), (-79, 1),
    (-78, 4),
]

AFRICA = [
    (-17, 15), (-16, 20), (-15, 25), (-11, 28), (-6, 33),
    (-5, 35), (0, 36), (5, 37), (10, 37), (11, 34),
    (15, 32), (20, 32), (25, 32), (30, 31), (32, 31),
    (34, 28), (36, 24), (37, 20), (39, 15), (41, 12),
    (43, 11), (46, 11), (51, 12), (51, 10), (48, 5),
    (44, 2), (41, -2), (40, -6), (39, -11), (37, -16),
    (35, -20), (33, -25), (31, -29), (28, -33), (25, -34),
    (20, -35), (18, -32), (16, -28), (14, -22), (13, -17),
    (12, -12), (12, -6), (9, -1), (9, 4), (4, 6),
    (-2, 5), (-8, 5), (-13, 8), (-15, 11),
]

EUROPE = [
    (-10, 36), (-9, 38), (-9, 43), (-4, 44), (-2, 44),
    (-1, 46), (-4, 48), (-2, 49), (0, 51), (2, 51),
    (4, 53), (6, 54), (8, 55), (8, 57), (10, 58),
    (6, 58), (5, 60), (6, 62), (10, 64), (13, 66),
    (16, 69), (20, 70), (25, 71), (29, 71), (32, 70),
    (35, 68), (40, 66), (42, 64), (44, 60), (42, 56),
    (40, 52), (38, 48), (36, 46), (33, 45), (30, 46),
    (28, 45), (27, 44), (24, 42), (23, 40), (22, 38),
    (26, 38), (23, 36), (21, 37), (19, 40), (16, 40),
    (13, 42), (10, 44), (8, 44), (5, 43), (3, 42),
    (0, 39), (-2, 37), (-5, 36), (-8, 36),
]

ASIA = [
    (28, 41), (30, 41), (30, 38), (27, 37), (30, 36),
    (33, 36), (36, 36), (36, 33), (35, 31), (38, 30),
    (42, 29), (45, 29), (48, 30), (50, 29), (52, 27),
    (55, 26), (57, 26), (58, 25), (61, 25), (64, 25),
    (66, 25), (67, 24), (69, 22), (70, 20), (72, 20),
    (74, 20), (76, 18), (76, 15), (77, 8), (80, 7),
    (80, 10), (80, 14), (84, 19), (87, 22), (89, 22),
    (91, 22), (92, 21), (93, 18), (94, 17), (96, 16),
    (97, 15), (98, 12), (100, 9), (101, 7), (103, 2),
    (104, 2), (105, 7), (106, 10), (107, 11), (109, 13),
    (108, 17), (107, 20), (109, 21), (111, 21), (113, 22),
    (116, 23), (118, 25), (120, 27), (121, 30), (122, 31),
    (121, 34), (122, 37), (124, 39), (126, 40), (128, 39),
    (130, 42), (132, 43), (135, 44), (138, 46), (140, 47),
    (141, 50), (142, 52), (141, 55), (139, 58), (137, 60),
    (140, 60), (145, 60), (150, 60), (156, 59), (158, 54),
    (160, 55), (162, 56), (162, 60), (165, 60), (168, 62),
    (170, 64), (170, 66), (173, 65), (178, 66), (178, 68),
    (172, 68), (168, 70), (162, 70), (158, 71), (154, 72),
    (148, 72), (142, 73), (136, 73), (130, 72), (124, 73),
    (118, 73), (112, 74), (106, 75), (100, 76), (94, 76),
    (88, 75), (82, 74), (76, 73), (70, 72), (66, 71),
    (60, 70), (56, 69), (52, 69), (48, 68), (44, 68),
    (40, 67), (36, 65), (33, 62), (31, 58), (30, 54),
    (28, 50), (27, 46), (27, 43),
]

AUSTRALIA = [
    (113, -22), (114, -28), (115, -32), (116, -35), (119, -34),
    (124, -33), (129, -32), (132, -32), (135, -35), (137, -35),
    (139, -37), (141, -38), (145, -38), (147, -39), (150, -37),
    (152, -34), (153, -31), (153, -27), (151, -24), (148, -20),
    (146, -19), (143, -17), (142, -15), (142, -11), (140, -12),
    (137, -12), (135, -12), (133, -12), (131, -12), (129, -14),
    (127, -14), (125, -16), (122, -17), (119, -19), (116, -20),
]

INDONESIA = [
    (95, 5), (98, 3), (100, 0), (102, -2), (104, -3),
    (106, -6), (108, -7), (110, -7), (112, -7), (114, -8),
    (116, -8), (118, -9), (120, -10), (122, -9), (124, -9),
    (126, -8), (128, -6), (130, -4), (131, -2), (132, -1),
    (134, -2), (136, -3), (138, -4), (140, -5), (141, -6),
    (140, -8), (138, -8), (136, -7), (134, -5), (132, -3),
    (130, -1), (128, 0), (126, 1), (124, 1), (122, 1),
    (120, 1), (118, 1), (116, 0), (114, 0), (112, 0),
    (110, 1), (108, 0), (106, 0), (104, 1), (102, 2),
    (100, 4), (98, 5),
]

JAPAN = [
    (130, 31), (132, 33), (134, 34), (136, 35), (138, 35),
    (140, 36), (141, 39), (141, 42), (143, 43), (145, 44),
    (142, 45), (140, 44), (139, 40), (137, 37), (134, 35),
    (131, 33),
]

BRITAIN = [
    (-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57),
    (0, 53), (-1, 51), (-3, 50),
]

NEW_ZEALAND = [
    (167, -45), (170, -42), (174, -39), (177, -38),
    (176, -40), (173, -41), (170, -43),
]

LAND = [
    NORTH_AMERICA, SOUTH_AMERICA, AFRICA, EUROPE, ASIA,
    AUSTRALIA, INDONESIA, JAPAN, BRITAIN, NEW_ZEALAND,
]


def _inside(lon, lat, poly):
    """Ray-casting point-in-polygon for one land outline."""
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > lat) != (yj > lat):
            x_at = xi + (lat - yi) * (xj - xi) / (yj - yi)
            if lon < x_at:
                inside = not inside
        j = i
    return inside


def on_land(lon, lat):
    return any(_inside(lon, lat, poly) for poly in LAND)


class DotMap:
    """A dot-grid world map inside a fixed pixel box.

    Projection is plain equirectangular: lon -180..180 spans the box
    width, lat 78..-58 spans the box height. Pins are placed by the
    same projection, then nudged apart when two land too close so
    their numbers stay readable.
    """

    PANEL = (226, 232, 238)   # pale blue-grey map background
    DOT = (62, 72, 88)        # slate dots
    PIN = (176, 30, 36)       # red pin, matches kicker red
    PIN_TEXT = (255, 255, 255)

    def __init__(self, box, font, lat_top=78.0, lat_bottom=-58.0,
                 step=4, dot=2):
        self.x0, self.y0, self.x1, self.y1 = box
        self.font = font
        self.lat_top = lat_top
        self.lat_bottom = lat_bottom
        self.step = step
        self.dot = dot

    def project(self, lon, lat):
        w = self.x1 - self.x0
        h = self.y1 - self.y0
        x = self.x0 + (lon + 180.0) / 360.0 * w
        y = self.y0 + (self.lat_top - lat) / (self.lat_top - self.lat_bottom) * h
        return x, y

    def _spread(self, pts, min_gap=20):
        """Push overlapping pins apart (repeated passes)."""
        pts = [list(p) for p in pts]
        for _ in range(30):
            moved = False
            for i in range(len(pts)):
                for j in range(i + 1, len(pts)):
                    dx = pts[j][0] - pts[i][0]
                    dy = pts[j][1] - pts[i][1]
                    d2 = dx * dx + dy * dy
                    if d2 < min_gap * min_gap and d2 > 0.01:
                        d = d2 ** 0.5
                        push = (min_gap - d) / 2.0
                        ux, uy = dx / d, dy / d
                        pts[i][0] -= ux * push
                        pts[i][1] -= uy * push
                        pts[j][0] += ux * push
                        pts[j][1] += uy * push
                        moved = True
            if not moved:
                break
        return pts

    def draw(self, draw, pins):
        """pins: list of (number, lon, lat)."""
        draw.rectangle([self.x0, self.y0, self.x1, self.y1],
                       fill=self.PANEL)
        w = self.x1 - self.x0
        h = self.y1 - self.y0
        # dot grid: sample lon/lat at each grid cell centre
        y = self.y0 + self.step // 2
        while y < self.y1:
            lat = self.lat_top - (y - self.y0) / h * (self.lat_top - self.lat_bottom)
            x = self.x0 + self.step // 2
            while x < self.x1:
                lon = (x - self.x0) / w * 360.0 - 180.0
                if on_land(lon, lat):
                    r = self.dot // 2
                    draw.rectangle([x - r, y - r, x + r, y + r],
                                   fill=self.DOT)
                x += self.step
            y += self.step
        # pins on top, spread so neighbours never collide
        pts = self._spread([self.project(lon, lat) for _, lon, lat in pins])
        for (num, _, _), (px, py) in zip(pins, pts):
            r = 7
            draw.ellipse([px - r, py - r, px + r, py + r], fill=self.PIN)
            label = str(num)
            tw = draw.textlength(label, font=self.font)
            th = self.font.getbbox("9")[3] - self.font.getbbox("9")[1]
            draw.text((px - tw / 2, py - th / 2 - 1), label,
                      font=self.font, fill=self.PIN_TEXT)
