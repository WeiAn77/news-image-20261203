"""Broadsheet layout engine for the news-image entry.

Reads data.json (panels, also-list, stats, timeline, regions, date
check), paints one 1024x1024 front page with PIL, and writes entry.png
next to this file. All art is code-drawn via scenes.py and map.py;
all text comes from data.json plus a few editorial constants below
(the red subhead, the HOW SURE legend, the footer lines).

Run:  python3 renderer.py            # writes entry.png
"""

import json
import os
from datetime import date

from PIL import Image, ImageDraw, ImageFont

import map as worldmap
import scenes

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = 1024
MARGIN = 14
RIGHT = PAGE - MARGIN            # 1010
CONTENT_W = RIGHT - MARGIN       # 996

# ------------------------------------------------------------------ palette
PAPER = (248, 243, 232)
INK = (17, 17, 17)
BODY_INK = (30, 30, 30)
GREY = (96, 96, 96)
RED = (176, 30, 36)
NAVY = (11, 42, 91)
GREEN = (34, 120, 60)
CLAIM = (192, 57, 43)
RULE = (40, 40, 40)
GOLD = (255, 205, 60)

REGION_COLOURS = {
    "North America": (31, 78, 121),
    "South Asia": (192, 57, 43),
    "East & SE Asia": (46, 107, 52),
    "Europe": (123, 45, 139),
    "Middle East": (179, 84, 30),
}

VERIFY_FILL = {"CONFIRMED": GREEN, "OFFICIAL": NAVY, "CLAIM": CLAIM}

# Editorial constants (edition-specific wording, not in data.json).
SUBHEAD = ["Delhi votes on 850 seats", "Huang faces the Senate",
           "One feared dead in L.A. storm"]
# Short timeline labels as printed (hand-shortened from data.json events).
TIMELINE_SHORT = {
    "00:07": "NATO briefing",
    "10:00": "Sensex closes",
    "10:30": "Delhi vote due",
    "13:00": "Kim at Party\u2026",
    "15:00": "Huang testifies",
    "15:30": "Aqua Splash\u2026",
    "21:00": "Wall Street closes",
}
# Words the headline title-caser leaves alone.
TITLE_KEEP = {"NATO", "NZ", "L.A.", "EU", "USA", "UK", "UN", "US", "AI",
              "F1", "MSF", "RBI", "GDP", "BBC", "AP", "U.S.", "U.K."}
TITLE_SMALL = {"a", "an", "the", "and", "or", "in", "on", "as", "at",
               "of", "to", "by", "for", "vs"}
HOW_SURE = ("HOW SURE:  OFFICIAL = authority record  \u00b7  "
            "CONFIRMED = 2+ wires  \u00b7  CLAIM = unverified side"
            " \u2014 sources named in every story")
FOOTER_SUFFIX = "deaths of 1 Dec shown as tributes"

FONT_DIR = "/usr/share/fonts/truetype"


def load_font(rel, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, rel), size)


class Fonts:
    """All faces used on the page, loaded once."""

    def __init__(self):
        self.masthead = load_font("dejavu/DejaVuSans-Bold.ttf", 13)
        self.title = load_font("noto/NotoSerifDisplay-Bold.ttf", 56)
        self.subhead = load_font("liberation/LiberationSerif-Italic.ttf", 20)
        self.stat_num = load_font("noto/NotoSerifDisplay-Bold.ttf", 28)
        self.stat_label = load_font("noto/NotoSans-Regular.ttf", 9)
        self.chip = load_font("dejavu/DejaVuSans-Bold.ttf", 12)
        self.timeline_label = load_font("liberation/LiberationSans-Bold.ttf", 12)
        self.timeline = load_font("liberation/LiberationSans-Regular.ttf", 11)
        self.timeline_bold = load_font("liberation/LiberationSans-Bold.ttf", 11)
        self.kicker = load_font("noto/NotoSans-CondensedBold.ttf", 11)
        self.kicker_sm = load_font("noto/NotoSans-CondensedBold.ttf", 11)
        self.verify = load_font("dejavu/DejaVuSans-Bold.ttf", 9)
        self.verify_sm = load_font("dejavu/DejaVuSans-Bold.ttf", 8)
        self.headline = load_font("dejavu/DejaVuSerif-Bold.ttf", 17)
        self.headline_sm = load_font("liberation/LiberationSerif-Bold.ttf", 15)
        self.body = load_font("noto/NotoSerif-Regular.ttf", 11)
        self.body_sm = load_font("noto/NotoSerif-Regular.ttf", 10)
        self.why = load_font("liberation/LiberationSans-Italic.ttf", 12)
        self.source = load_font("noto/NotoSerif-Regular.ttf", 11)
        self.source_sm = load_font("noto/NotoSerif-Regular.ttf", 10)
        self.section = load_font("dejavu/DejaVuSans-Bold.ttf", 15)
        self.note = load_font("dejavu/DejaVuSans.ttf", 10)
        self.also = load_font("liberation/LiberationSans-Regular.ttf", 10)
        self.also_bold = load_font("liberation/LiberationSans-Bold.ttf", 10)
        self.legend = load_font("dejavu/DejaVuSans.ttf", 11)
        self.how = load_font("dejavu/DejaVuSans.ttf", 11)
        self.how_bold = load_font("dejavu/DejaVuSans-Bold.ttf", 11)
        self.date_label = load_font("dejavu/DejaVuSans-Bold.ttf", 12)
        self.date_text = load_font("dejavu/DejaVuSans.ttf", 11)
        self.footer = load_font("dejavu/DejaVuSans-Bold.ttf", 13)
        self.footer_src = load_font("dejavu/DejaVuSans.ttf", 11)
        # scene faces
        self.badge = load_font("dejavu/DejaVuSans-Bold.ttf", 13)
        self.chip_scene = load_font("dejavu/DejaVuSans-Bold.ttf", 11)
        self.swatch = load_font("dejavu/DejaVuSans-Bold.ttf", 16)
        self.pin = load_font("dejavu/DejaVuSans-Bold.ttf", 10)

    def scene_fonts(self):
        return {"badge": self.badge, "chip": self.chip_scene,
                "swatch": self.swatch}


class Broadsheet:
    """One front page, built section by section, top to bottom."""

    def __init__(self, data):
        self.data = data
        self.fonts = Fonts()
        self.img = Image.new("RGB", (PAGE, PAGE), PAPER)
        self.d = ImageDraw.Draw(self.img)
        y, m, d = (int(v) for v in data["edition_date"].split("-"))
        self.day = date(y, m, d)
        self.day_name = data.get("day_name") or self.day.strftime("%A")
        self.month_name = self.day.strftime("%B")
        self.title_date = (f"{self.day_name} {self.day.day} "
                           f"{self.month_name} {self.day.year}")

    # ------------------------------------------------------------ text tools
    def wrap(self, text, font, width, max_lines=None):
        """Greedy word wrap; returns a list of lines."""
        lines, cur = [], ""
        for word in text.split():
            trial = f"{cur} {word}".strip()
            if self.d.textlength(trial, font=font) <= width or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
                if max_lines and len(lines) == max_lines:
                    return lines
        if cur:
            lines.append(cur)
        return lines

    def trunc(self, text, font, width, ellipsis=True):
        """Shorten one line to width, optionally with an ellipsis."""
        if self.d.textlength(text, font=font) <= width:
            return text
        cut = "…" if ellipsis else ""
        while text and self.d.textlength(text + cut, font=font) > width:
            text = text[:-1].rstrip()
        return text + cut

    def titlecase(self, headline):
        """data.json headlines are ALL CAPS; the page prints title case.

        Small words stay lowercase mid-headline, acronyms in TITLE_KEEP
        stay uppercase, hyphenated parts are cased separately, and a
        word starting with a digit or symbol (``1.2TN``, ``$96``) is
        just lowercased.
        """
        out = []
        for i, word in enumerate(headline.split(" ")):
            core = word.rstrip(",:;")
            trail = word[len(core):]
            if core in TITLE_KEEP:
                out.append(word)
                continue
            cased = []
            for j, part in enumerate(core.split("-")):
                if part in TITLE_KEEP:
                    cased.append(part)
                elif part.lower() in TITLE_SMALL and (i > 0 or j > 0):
                    cased.append(part.lower())
                else:
                    low = part.lower()
                    cased.append(low[:1].upper() + low[1:]
                                   if low[:1].isalpha() else low)
            out.append("-".join(cased) + trail)
        return " ".join(out)

    def fit_words(self, text, font, width):
        """Shorten to whole words plus "..." so it fits width.

        The printed also-list never cuts a word in half and never
        shows half a "(Source)": it drops trailing words instead.
        Only called when the headline plus "..." already overflows, so
        at least one word always comes off.
        """
        words = text.split(" ")
        while len(words) > 1:
            words.pop()
            if self.d.textlength(" ".join(words) + "...",
                                 font=font) <= width:
                return " ".join(words) + "..."
        return self.trunc(text, font, width)

    def rule(self, y, weight=2):
        self.d.rectangle([MARGIN, y, RIGHT, y + weight - 1], fill=RULE)

    # ------------------------------------------------------------ masthead
    def masthead(self):
        f = self.fonts
        self.d.text((MARGIN, 11), "THE WORLD IN ONE DAY",
                    font=f.masthead, fill=NAVY)
        total = len(self.data["panels"]) + len(self.data["also"])
        fields = len({p["topic"] for p in self.data["panels"]})
        right = (f"{total} DATED STORIES \u00b7 "
                 f"{len(self.data['regions'])} REGIONS \u00b7 "
                 f"{fields} FIELDS \u2014 ALL FROM "
                 f"{self.title_date.upper()}")
        tw = self.d.textlength(right, font=f.masthead)
        self.d.text((RIGHT - tw, 11), right, font=f.masthead, fill=INK)
        self.rule(25)
        # big serif title, centred
        tw = self.d.textlength(self.title_date, font=f.title)
        self.d.text(((PAGE - tw) / 2, 30), self.title_date,
                    font=f.title, fill=INK)
        sub = "  \u00b7  ".join(SUBHEAD)
        tw = self.d.textlength(sub, font=f.subhead)
        self.d.text(((PAGE - tw) / 2, 90), sub, font=f.subhead, fill=RED)
        self.rule(109)

    # ------------------------------------------------------------ stat strip
    def stat_strip(self):
        f = self.fonts
        stats = self.data["stats"]
        col_w = CONTENT_W / len(stats)
        for i, st in enumerate(stats):
            cx = MARGIN + col_w * (i + 0.5)
            val = st["value"]
            tw = self.d.textlength(val, font=f.stat_num)
            self.d.text((cx - tw / 2, 114), val, font=f.stat_num, fill=INK)
            lab = st["label"]
            tw = self.d.textlength(lab, font=f.stat_label)
            self.d.text((cx - tw / 2, 143), lab, font=f.stat_label,
                        fill=BODY_INK)
            if i:
                x = MARGIN + col_w * i
                self.d.line([(x, 116), (x, 150)], fill=(190, 182, 168),
                            width=1)
        self.rule(156)

    # ------------------------------------------------------------ region chips
    def region_chips(self):
        f = self.fonts
        x = MARGIN
        for reg in self.data["regions"]:
            label = f"{reg['name']} {reg['count']}"
            tw = self.d.textlength(label, font=f.chip)
            col = REGION_COLOURS.get(reg["name"], NAVY)
            self.d.rectangle([x, 159, x + tw + 16, 177], fill=col)
            self.d.text((x + 8, 162), label, font=f.chip,
                        fill=(255, 255, 255))
            x += tw + 16 + 6
        self.rule(181)

    # ------------------------------------------------------------ timeline
    def _short_event(self, event, limit=16):
        if ":" in event:
            event = event.split(":", 1)[0]
        if len(event) <= limit:
            return event
        cut = event[:limit]
        if " " in cut:
            cut = cut.rsplit(" ", 1)[0]
        return cut + "…"

    def timeline(self):
        f = self.fonts
        y = 186
        label = "THE DAY IN UTC"
        self.d.text((MARGIN, y), label, font=f.timeline_label, fill=NAVY)
        x = MARGIN + self.d.textlength(label, font=f.timeline_label) + 18
        parts = []
        for item in self.data["timeline"]:
            short = TIMELINE_SHORT.get(item["time"])
            parts.append((item["time"],
                          short if short else self._short_event(item["event"])))
        # shrink event text until the whole strip fits
        while True:
            width = x
            for t, ev in parts:
                width += (self.d.textlength(t, font=f.timeline_bold)
                          + self.d.textlength(" " + ev, font=f.timeline)
                          + self.d.textlength("  \u00b7  ", font=f.timeline))
            if width <= RIGHT or all(len(ev) <= 4 for _, ev in parts):
                break
            parts = [(t, ev[:-2] + "…" if len(ev) > 5 else ev)
                     for t, ev in parts]
        for i, (t, ev) in enumerate(parts):
            if i:
                self.d.text((x, y), " \u00b7 ", font=f.timeline, fill=GREY)
                x += self.d.textlength(" \u00b7 ", font=f.timeline)
            self.d.text((x, y), t, font=f.timeline_bold, fill=INK)
            x += self.d.textlength(t, font=f.timeline_bold)
            self.d.text((x, y), " " + ev, font=f.timeline, fill=BODY_INK)
            x += self.d.textlength(" " + ev, font=f.timeline)
        self.rule(204)

    # ------------------------------------------------------------ panels
    def _verify_badge(self, x_right, y, verify, small):
        f = self.fonts
        font = f.verify_sm if small else f.verify
        h = 12 if small else 13
        tw = self.d.textlength(verify, font=font)
        x0 = x_right - tw - 8
        self.d.rectangle([x0, y, x_right, y + h],
                         fill=VERIFY_FILL[verify])
        self.d.text((x0 + 4, y + 1), verify, font=font,
                    fill=(255, 255, 255))
        return x0  # left edge, so the kicker can stop before it

    def _panel_text(self, panel, x, w, y0, large):
        f = self.fonts
        kfont = f.kicker if large else f.kicker_sm
        hfont = f.headline if large else f.headline_sm
        bfont = f.body if large else f.body_sm
        sfont = f.source if large else f.source_sm
        head_lh = 21 if large else 15
        body_lh = 14 if large else 13
        # verify badge first, then kicker truncated to stop before it
        badge_left = self._verify_badge(x + w, y0, panel["verify"],
                                        small=not large)
        kicker = self.trunc(panel["kicker"], kfont,
                            badge_left - x - 6, ellipsis=False)
        self.d.text((x, y0), kicker, font=kfont, fill=RED)
        # headline, two lines, title-cased like the printed page
        lines = self.wrap(self.titlecase(panel["headline"]), hfont, w,
                          max_lines=2)
        hy = y0 + (18 if large else 14)
        for line in lines:
            self.d.text((x, hy), line, font=hfont, fill=INK)
            hy += head_lh
        # body, two lines, cut without ellipsis
        by = hy + (2 if large else 1)
        lines = self.wrap(panel["body"], bfont, w, max_lines=2)
        for line in lines:
            self.d.text((x, by), line, font=bfont, fill=BODY_INK)
            by += body_lh
        # large panels add a WHY IT MATTERS line, truncated with …
        if large:
            why = "WHY IT MATTERS: " + panel["why"]
            why = self.trunc(why, f.why, w)
            self.d.text((x, by + 1), why, font=f.why, fill=BODY_INK)
            by += 13
        src = f"({panel['source']})"
        if large and panel.get("utc"):
            src += f"  {panel['utc']} UTC"
        self.d.text((x, by + 1), src, font=sfont, fill=GREY)

    def panels(self):
        f = self.fonts
        sf = f.scene_fonts()
        panels = self.data["panels"]
        large_x = [MARGIN, 350, 686]
        small_x = [MARGIN, 266, 518, 770]
        # top row: three large panels
        for i, panel in enumerate(panels[:3]):
            x = large_x[i]
            scenes.draw_scene(self.d, (x, 210, x + 325, 304), panel, sf)
            self._panel_text(panel, x, 325, 308, large=True)
        self.rule(424)
        # two rows of four small panels
        for row, y_scene in enumerate((430, 568)):
            for i, panel in enumerate(panels[3 + row * 4: 7 + row * 4]):
                x = small_x[i]
                scenes.draw_scene(self.d, (x, y_scene, x + 241,
                                           y_scene + 48), panel, sf)
                self._panel_text(panel, x, 241, y_scene + 53, large=False)
        self.rule(706)

    # ------------------------------------------------------------ map + also
    def map_and_also(self):
        f = self.fonts
        y_head = 714
        self.d.text((MARGIN, y_head), "WHERE IT HAPPENED",
                    font=f.section, fill=INK)
        note = "numbers match pictures 1–11"
        tw = self.d.textlength(note, font=f.note)
        self.d.text((340 - tw, y_head + 3), note, font=f.note, fill=GREY)
        also_head = ("ALSO ON " + self.title_date.upper() +
                     " — 20 MORE DATED STORIES")
        self.d.text((360, y_head), also_head, font=f.section, fill=INK)
        # dotted map with numbered pins
        pins = [(p["n"], p["lon"], p["lat"]) for p in self.data["panels"]]
        worldmap.DotMap((MARGIN, 729, 340, 878), f.pin).draw(self.d, pins)
        # region legend under the map
        lx, ly = MARGIN, 884
        for row in (self.data["regions"][:3], self.data["regions"][3:]):
            x = lx
            for reg in row:
                col = REGION_COLOURS.get(reg["name"], NAVY)
                self.d.ellipse([x, ly + 2, x + 8, ly + 10], fill=col)
                label = f"{reg['name']} ({reg['count']})"
                self.d.text((x + 12, ly), label, font=f.legend,
                            fill=BODY_INK)
                x += 12 + self.d.textlength(label, font=f.legend) + 22
            ly += 15
        # also-list: two columns of ten
        items = self.data["also"]
        for col in range(2):
            x = 360 if col == 0 else 682
            w = 310 if col == 0 else 318
            for r in range(10):
                item = items[col * 10 + r]
                y = 736 + r * 13
                num = str(item["n"])
                self.d.text((x, y), num, font=f.also_bold, fill=RED)
                nx = x + self.d.textlength(num + " ", font=f.also_bold)
                city = item["city"]
                head = item["headline"]
                src = item.get("source", "")
                full = f"{city}: {head} ({src})" if src else f"{city}: {head}"
                # city bold, then headline; the source is shown only
                # when the whole line fits -- never a half source, and
                # a long headline loses whole words, never half a word
                self.d.text((nx, y), city + ": ", font=f.also_bold,
                            fill=INK)
                rx = nx + self.d.textlength(city + ": ", font=f.also_bold)
                avail = w - (rx - x)
                full = f"{head} ({src})" if src else head
                if self.d.textlength(full, font=f.also) <= avail:
                    rest = full
                elif self.d.textlength(head + "...", font=f.also) <= avail:
                    rest = head + "..."
                else:
                    rest = self.fit_words(head, f.also, avail)
                self.d.text((rx, y), rest, font=f.also, fill=BODY_INK)
        self.rule(911)

    # ------------------------------------------------------------ footer
    def footer(self):
        f = self.fonts
        # HOW SURE legend
        self.d.text((MARGIN, 918), "HOW SURE:", font=f.how_bold, fill=INK)
        x = MARGIN + self.d.textlength("HOW SURE:  ", font=f.how_bold)
        self.d.text((x, 918), HOW_SURE[len("HOW SURE:  "):],
                    font=f.how, fill=BODY_INK)
        self.rule(931)
        # DATE CHECK box
        excluded = self.data["date_check"]["excluded"]
        text = "Left out as other days' news: " + "; ".join(excluded) + "."
        self.d.rectangle([MARGIN, 937, RIGHT, 959], outline=RED, width=1)
        label = "DATE CHECK"
        lw = self.d.textlength(label, font=f.date_label)
        self.d.text((MARGIN + 6, 941), label, font=f.date_label, fill=RED)
        indent = MARGIN + 6 + lw + 8
        lines = self.wrap(text, f.date_text, RIGHT - 6 - indent,
                          max_lines=2)
        for i, line in enumerate(lines):
            self.d.text((indent, 941 + i * 11), line, font=f.date_text,
                        fill=BODY_INK)
        # footer lines, centred
        foot1 = f"Stories dated {self.title_date} \u2014 {FOOTER_SUFFIX}"
        tw = self.d.textlength(foot1, font=f.footer)
        self.d.text(((PAGE - tw) / 2, 970), foot1, font=f.footer, fill=INK)
        foot2 = "Original vector art & map  \u00b7  Sources: " \
            + self.data["sources"]
        tw = self.d.textlength(foot2, font=f.footer_src)
        self.d.text(((PAGE - tw) / 2, 988), foot2, font=f.footer_src,
                    fill=GREY)

    def render(self):
        self.masthead()
        self.stat_strip()
        self.region_chips()
        self.timeline()
        self.panels()
        self.map_and_also()
        self.footer()
        return self.img


def main():
    with open(os.path.join(HERE, "data.json"), encoding="utf-8") as fh:
        data = json.load(fh)
    page = Broadsheet(data).render()
    out = os.path.join(HERE, "entry.png")
    page.save(out)
    print(f"wrote {out} ({os.path.getsize(out)} bytes)")


if __name__ == "__main__":
    main()
