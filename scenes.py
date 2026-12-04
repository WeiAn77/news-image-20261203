"""Code-drawn scenes for the broadsheet's illustrated panels.

Every panel gets a small vector scene painted with PIL shapes only --
no pasted images. A Scene wraps an ImageDraw plus its box and offers
fractional coordinates (0..1 across the box) so each painter reads as
a sketch in relative terms, not a list of magic pixels.

Painters are keyed by panel topic (data.json "topic"). The renderer
calls draw_scene(draw, box, panel, fonts) and gets back nothing; the
scene, the number badge and the caption chip are all painted here.
"""

# ---------------------------------------------------------------- palette
INK = (17, 17, 17)
PAPER = (248, 243, 232)
NAVY = (11, 42, 91)          # number badge / OFFICIAL
GOLD = (255, 205, 60)        # caption-chip text, sun, stars
CHIP_BG = (10, 10, 12)       # caption chip background
GREEN = (34, 120, 60)        # lawn, trend line
RED = (176, 30, 36)          # kicker red, flags


class Scene:
    """A drawing surface clipped to one panel's scene box."""

    def __init__(self, draw, box):
        self.d = draw
        self.x0, self.y0, self.x1, self.y1 = box
        self.w = self.x1 - self.x0
        self.h = self.y1 - self.y0

    # -- fractional helpers -------------------------------------------
    def X(self, fx):
        return self.x0 + fx * self.w

    def Y(self, fy):
        return self.y0 + fy * self.h

    def box(self, fx0, fy0, fx1, fy1, fill, outline=None):
        self.d.rectangle([self.X(fx0), self.Y(fy0),
                          self.X(fx1), self.Y(fy1)],
                         fill=fill, outline=outline)

    def disc(self, fx, fy, r, fill):
        cx, cy = self.X(fx), self.Y(fy)
        self.d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)

    def poly(self, pts, fill):
        self.d.polygon([(self.X(fx), self.Y(fy)) for fx, fy in pts],
                       fill=fill)

    def line(self, pts, fill, width=1):
        self.d.line([(self.X(fx), self.Y(fy)) for fx, fy in pts],
                    fill=fill, width=width)

    def sky(self, top, bottom):
        """Vertical gradient painted as one-pixel-high bands."""
        steps = max(2, int(self.h))
        for i in range(steps):
            t = i / max(1, steps - 1)
            col = tuple(int(top[c] + (bottom[c] - top[c]) * t)
                        for c in range(3))
            y = self.y0 + i * self.h / steps
            self.d.rectangle([self.x0, y, self.x1, y + self.h / steps + 1],
                             fill=col)

    # -- shared furniture ----------------------------------------------
    def badge(self, n, font):
        """Number badge: navy disc, white number, top-left corner."""
        cx, cy, r = self.x0 + 13, self.y0 + 13, 12
        self.d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=NAVY)
        label = str(n)
        tw = self.d.textlength(label, font=font)
        th = font.getbbox("9")[3] - font.getbbox("9")[1]
        self.d.text((cx - tw / 2, cy - th / 2 - 1), label,
                    font=font, fill=(255, 255, 255))

    def chip(self, text, font):
        """Black caption chip, bottom-right inside the scene."""
        tw = self.d.textlength(text, font=font)
        pad = 7
        x1 = self.x1 - 4
        x0 = x1 - tw - pad * 2
        y1 = self.y1 - 4
        y0 = y1 - 17
        self.d.rectangle([x0, y0, x1, y1], fill=CHIP_BG)
        self.d.text((x0 + pad, y0 + 3), text, font=font, fill=GOLD)


# ---------------------------------------------------------------- painters
def _parliament(s, fonts):
    s.sky((238, 230, 208), (214, 198, 164))
    s.disc(0.88, 0.22, 11, GOLD)                       # sun
    s.box(0.10, 0.42, 0.86, 0.80, (196, 180, 150))    # hall
    s.poly([(0.06, 0.44), (0.48, 0.26), (0.90, 0.44)],
           (210, 196, 168))                            # pediment
    s.box(0.46, 0.10, 0.50, 0.28, (90, 80, 60))       # flag pole
    s.box(0.50, 0.10, 0.62, 0.17, RED)                # flag
    for i in range(5):                                 # columns
        fx = 0.16 + i * 0.15
        s.box(fx, 0.46, fx + 0.055, 0.80, (232, 222, 200))
    s.box(0.10, 0.80, 0.86, 0.84, (170, 152, 120))    # plinth
    s.box(0.0, 0.88, 1.0, 1.0, GREEN)                 # lawn
    s.chip("363 VOTES FOR", fonts["chip"])


def _chips(s, fonts):
    s.box(0, 0, 1, 1, (13, 34, 56))
    s.box(0.08, 0.30, 0.62, 0.78, (24, 52, 82))       # die
    s.box(0.08, 0.30, 0.62, 0.78, None, outline=(70, 110, 150))
    for i, (fy, ln) in enumerate([(0.38, 0.42), (0.48, 0.34),
                                  (0.58, 0.46), (0.68, 0.30)]):
        s.line([(0.13, fy), (0.13 + ln, fy)], (88, 220, 140), width=4)
        s.disc(0.13 + ln, fy, 3, (88, 220, 140))
    # gold shield with a check
    s.poly([(0.80, 0.14), (0.94, 0.14), (0.94, 0.34),
            (0.87, 0.46), (0.80, 0.34)], (212, 164, 32))
    s.line([(0.83, 0.29), (0.86, 0.34), (0.92, 0.22)],
           (20, 20, 20), width=3)
    s.chip("CHIPS TO CHINA?", fonts["chip"])


def _storm(s, fonts):
    s.sky((52, 60, 84), (28, 32, 54))
    s.disc(0.85, 0.16, 13, (70, 76, 100))             # cloud moon
    s.poly([(0.10, 0.30), (0.42, 0.30), (0.34, 0.12),
            (0.18, 0.20)], (40, 44, 66))              # cloud
    for i in range(14):                                 # rain
        fx = 0.04 + i * 0.068
        s.line([(fx, 0.30), (fx - 0.02, 0.58)],
               (150, 170, 200), width=2)
    # house silhouette with one lit window
    s.box(0.14, 0.62, 0.34, 0.92, (16, 18, 30))
    s.poly([(0.12, 0.63), (0.24, 0.50), (0.36, 0.63)], (12, 14, 24))
    s.box(0.20, 0.70, 0.27, 0.80, GOLD)
    # lightning bolt, right of the house
    s.poly([(0.66, 0.20), (0.72, 0.20), (0.67, 0.42), (0.73, 0.42),
            (0.62, 0.66), (0.65, 0.46), (0.60, 0.46)], GOLD)
    s.box(0.0, 0.92, 1.0, 1.0, (20, 60, 80))         # flood water
    s.chip("10.11 IN OF RAIN", fonts["chip"])


def _diplomacy(s, fonts):
    s.box(0, 0, 1, 1, (28, 61, 123))
    s.disc(0.10, 0.20, 10, GOLD)                      # sun
    for k in range(12):                                # rays
        import math
        a = k * math.pi / 6
        s.line([(0.10 + 0.13 * math.cos(a), 0.20 + 0.13 * math.sin(a) * 0.5),
                (0.10 + 0.18 * math.cos(a), 0.20 + 0.18 * math.sin(a) * 0.5)],
               GOLD, width=2)
    # two flags on poles: China red, Korea blue-white-red bands
    for fx, bands in [(0.34, [(0, 1.0, (206, 32, 40))]),
                      (0.62, [(0, 0.33, (20, 60, 160)),
                              (0.33, 0.66, (255, 255, 255)),
                              (0.66, 1.0, (206, 32, 40))])]:
        s.box(fx, 0.18, fx + 0.012, 0.86, (220, 220, 220))
        for fy0, fy1, col in bands:
            s.box(fx + 0.012, 0.22 + fy0 * 0.24,
                  fx + 0.16, 0.22 + fy1 * 0.24, col)
    s.disc(0.385, 0.29, 2, GOLD)
    s.disc(0.41, 0.26, 1, GOLD)
    # bunting
    for i, col in enumerate([(206, 32, 40), (34, 120, 60),
                             (255, 255, 255), (212, 164, 32)]):
        fx = 0.30 + i * 0.12
        s.poly([(fx, 0.62), (fx + 0.09, 0.62), (fx + 0.045, 0.74)], col)


def _markets(s, fonts):
    s.box(0, 0, 1, 1, (245, 243, 234))
    bars = [(0.10, 0.55, 0.62, (192, 57, 43)),
            (0.20, 0.42, 0.50, (34, 120, 60)),
            (0.30, 0.60, 0.68, (192, 57, 43)),
            (0.40, 0.38, 0.46, (34, 120, 60)),
            (0.50, 0.52, 0.60, (192, 57, 43)),
            (0.60, 0.30, 0.38, (34, 120, 60)),
            (0.70, 0.44, 0.52, (192, 57, 43)),
            (0.80, 0.26, 0.34, (34, 120, 60))]
    for fx, fy0, fy1, col in bars:
        s.box(fx, fy0, fx + 0.055, fy1, col)
        s.line([(fx + 0.027, fy0 - 0.08), (fx + 0.027, fy1 + 0.08)],
               col, width=2)
    s.line([(0.06, 0.62), (0.30, 0.50), (0.55, 0.42), (0.92, 0.20)],
           (20, 90, 50), width=3)
    s.poly([(0.92, 0.20), (0.84, 0.20), (0.88, 0.12)], (20, 90, 50))
    s.box(0.0, 0.88, 1.0, 0.90, (180, 170, 150))      # baseline


def _culture(s, fonts):
    s.box(0, 0, 1, 1, (245, 243, 234))
    swatches = [(64, 178, 190), (38, 150, 165), (18, 120, 140),
                (120, 200, 205), (90, 190, 195)]
    for i, col in enumerate(swatches):
        s.box(0.06 + i * 0.19, 0.16, 0.06 + (i + 1) * 0.19 - 0.02,
              0.52, col)
    s.box(0.06, 0.60, 0.94, 0.62, (200, 190, 170))
    label = "14-4812"
    tw = s.d.textlength(label, font=fonts["swatch"])
    s.d.text((s.x0 + (s.w - tw) / 2, s.Y(0.68)), label,
             font=fonts["swatch"], fill=INK)


def _business(s, fonts):
    s.box(0, 0, 1, 1, (16, 20, 34))
    for fx, fy in [(0.08, 0.12), (0.22, 0.08), (0.45, 0.15),
                   (0.70, 0.10), (0.88, 0.18), (0.95, 0.06)]:
        s.disc(fx, fy, 1, (255, 255, 255))
    s.disc(0.86, 0.20, 7, (235, 230, 200))            # moon
    heights = [(0.06, 0.55, 0.20), (0.24, 0.40, 0.38),
               (0.46, 0.62, 0.60), (0.64, 0.45, 0.78),
               (0.82, 0.58, 0.94)]
    for fx0, fy0, fx1 in heights:
        s.box(fx0, fy0, fx1, 1.0, (34, 38, 58))
        for wy in (fy0 + 0.12, fy0 + 0.26, fy0 + 0.40):
            for wx in (fx0 + 0.03, fx0 + 0.08):
                if wx < fx1 - 0.02 and wy < 0.92:
                    s.box(wx, wy, wx + 0.03, wy + 0.07, GOLD)
    s.box(0.48, 0.50, 0.58, 0.58, (34, 120, 60))      # lit sign


def _film(s, fonts):
    s.box(0, 0, 1, 1, (28, 28, 38))
    s.box(0.04, 0.30, 0.96, 0.72, (12, 12, 16))       # strip
    for i in range(3):
        fx0 = 0.08 + i * 0.30
        s.box(fx0, 0.36, fx0 + 0.24, 0.66, (52, 52, 68),
              outline=(120, 120, 140))
    for i in range(9):                                 # sprockets
        s.box(0.06 + i * 0.10, 0.31, 0.06 + i * 0.10 + 0.04,
              0.35, (230, 230, 230))
        s.box(0.06 + i * 0.10, 0.67, 0.06 + i * 0.10 + 0.04,
              0.71, (230, 230, 230))
    # gold star in the middle frame
    import math
    cx, cy, r0, r1 = 0.53, 0.51, 0.05, 0.11
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        r = r1 if k % 2 == 0 else r0
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a) * 0.9))
    s.poly(pts, GOLD)


def _war(s, fonts):
    s.box(0, 0, 1, 1, (40, 26, 40))
    for fx, fy in [(0.18, 0.30), (0.34, 0.42), (0.52, 0.34),
                   (0.68, 0.48), (0.82, 0.40)]:
        s.disc(fx, fy, 3, (120, 120, 130))            # towns
    for i in range(9):                                 # front line
        fx = 0.10 + i * 0.10
        fy = 0.62 - 0.10 * abs(i - 4) / 4.0
        s.disc(fx, fy, 3, (230, 110, 30))
    s.line([(0.10, 0.62), (0.50, 0.52), (0.90, 0.58)],
           (230, 110, 30), width=2)
    import math                                        # blast
    cx, cy = 0.80, 0.24
    pts = []
    for k in range(12):
        a = k * math.pi / 6
        r = 0.13 if k % 2 == 0 else 0.05
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a) * 0.55))
    s.poly(pts, (240, 180, 40))


def _sanctions(s, fonts):
    s.box(0, 0, 1, 1, (178, 205, 215))                # sky-sea
    s.box(0.0, 0.55, 1.0, 1.0, (120, 165, 185))       # sea
    for i in range(5):                                 # waves
        fx = 0.04 + i * 0.20
        s.line([(fx, 0.68), (fx + 0.08, 0.64), (fx + 0.16, 0.68)],
               (230, 240, 245), width=2)
    s.box(0.16, 0.42, 0.84, 0.58, (40, 44, 54))       # hull
    s.poly([(0.16, 0.42), (0.10, 0.58), (0.16, 0.58)], (40, 44, 54))
    s.poly([(0.84, 0.42), (0.90, 0.58), (0.84, 0.58)], (40, 44, 54))
    for i, col in enumerate([(192, 57, 43), (240, 240, 240),
                             (192, 57, 43)]):           # containers
        s.box(0.20 + i * 0.20, 0.26, 0.20 + (i + 1) * 0.20 - 0.03,
              0.42, col)
    s.box(0.72, 0.14, 0.76, 0.26, (60, 60, 70))        # funnel
    for fx in (0.30, 0.50, 0.70):                      # life rings
        s.disc(fx, 0.50, 6, (240, 240, 240))
        s.disc(fx, 0.50, 3, (192, 57, 43))


def _sport(s, fonts):
    s.box(0, 0, 1, 1, (30, 90, 50))
    for i in range(6):                                 # pitch stripes
        s.box(0.0, 0.55 + i * 0.075, 1.0, 0.55 + (i + 1) * 0.075,
              (46, 130, 60) if i % 2 == 0 else (36, 110, 52))
    s.box(0.0, 0.0, 1.0, 0.30, (120, 30, 40))         # stands
    for i in range(12):
        s.box(0.03 + i * 0.08, 0.08, 0.03 + i * 0.08 + 0.05,
              0.22, (200, 200, 210) if i % 2 else (240, 240, 240))
    s.box(0.0, 0.30, 1.0, 0.34, (220, 220, 220))      # stand edge
    for fx in (0.12, 0.88):                            # floodlights
        s.box(fx, 0.34, fx + 0.012, 0.55, (220, 220, 220))
        s.box(fx - 0.03, 0.30, fx + 0.04, 0.36, GOLD)
    s.line([(0.46, 0.55), (0.54, 0.55)], (255, 255, 255), width=2)
    s.disc(0.50, 0.80, 4, (255, 255, 255))            # ball


PAINTERS = {
    "PARLIAMENT": _parliament,
    "TECH": _chips,
    "WEATHER": _storm,
    "DIPLOMACY": _diplomacy,
    "MARKETS": _markets,
    "CULTURE": _culture,
    "BUSINESS": _business,
    "FILM": _film,
    "WAR": _war,
    "SANCTIONS": _sanctions,
    "SPORT": _sport,
    "CRICKET": _sport,
}

# Large panels (top row) carry a caption chip; small ones do not.
CHIPPED = {"PARLIAMENT", "TECH", "WEATHER"}


def draw_scene(draw, box, panel, fonts):
    """Paint one panel's scene, badge and (for large panels) chip."""
    s = Scene(draw, box)
    painter = PAINTERS.get(panel.get("topic", ""), _parliament)
    painter(s, fonts)
    s.badge(panel["n"], fonts["badge"])
