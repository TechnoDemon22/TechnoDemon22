"""Tiny SVG document builder with font-outline text.

Text is drawn as glyph outlines referenced with <use>, so every viewer
(GitHub web, the mobile apps, any browser) shows exactly the same type
without loading a font.
"""
import json
import os
from xml.sax.saxutils import escape

FONT_DIR = os.path.join(os.path.dirname(__file__), os.pardir, "fonts")
PREFIX = {"barlow-400": "r", "barlow-500": "m", "barlow-600": "s"}


class Font:
    _cache = {}

    def __new__(cls, key):
        if key not in cls._cache:
            obj = super().__new__(cls)
            with open(os.path.join(FONT_DIR, f"{key}.json"), encoding="utf-8") as f:
                data = json.load(f)
            obj.key = key
            obj.prefix = PREFIX[key]
            obj.upm = data["upm"]
            obj.glyphs = data["glyphs"]
            obj.kern = data["kern"]
            obj.cap = data["capHeight"]
            obj.xh = data["xHeight"]
            cls._cache[key] = obj
        return cls._cache[key]

    def layout(self, s, tracking=0):
        """Return [(char, x_in_font_units)], total_advance_in_font_units."""
        out, x, prev = [], 0, None
        for ch in s:
            g = self.glyphs.get(ch) or self.glyphs["?"]
            if prev is not None:
                x += self.kern.get(prev + ch, 0) + tracking
            out.append((ch if ch in self.glyphs else "?", x))
            x += g["a"]
            prev = ch
        return out, x

    def width(self, s, size, tracking=0):
        return self.layout(s, tracking)[1] * size / self.upm

    def wrap(self, s, size, max_w, tracking=0):
        lines, cur = [], ""
        for word in s.split():
            trial = f"{cur} {word}".strip()
            if cur and self.width(trial, size, tracking) > max_w:
                lines.append(cur)
                cur = word
            else:
                cur = trial
        if cur:
            lines.append(cur)
        return lines

    def fit(self, s, size, max_w, tracking=0):
        """Trim with an ellipsis so the string fits max_w."""
        if self.width(s, size, tracking) <= max_w:
            return s
        while s and self.width(s + "…", size, tracking) > max_w:
            s = s[:-1].rstrip()
        return s + "…"


def regular():
    return Font("barlow-400")


def medium():
    return Font("barlow-500")


def semibold():
    return Font("barlow-600")


class Doc:
    def __init__(self, w, h, title, desc=""):
        self.w, self.h = w, h
        self.title, self.desc = title, desc
        self.defs, self.body, self.css = [], [], []
        self._glyphs = set()

    # -- assembly ---------------------------------------------------------
    def add(self, *parts):
        self.body.extend(parts)

    def define(self, *parts):
        self.defs.extend(parts)

    def style(self, css):
        self.css.append(css)

    def text(self, font, s, x, y, size, fill, anchor="start", tracking=0, opacity=None, attrs=""):
        items, total = font.layout(s, tracking)
        k = size / font.upm
        if anchor == "end":
            x -= total * k
        elif anchor == "middle":
            x -= total * k / 2
        uses = []
        for ch, gx in items:
            g = font.glyphs[ch]
            if not g["d"]:
                continue  # spaces
            gid = f"{font.prefix}{ord(ch):x}"
            if gid not in self._glyphs:
                self._glyphs.add(gid)
                self.defs.append(f'<path id="{gid}" d="{g["d"]}"/>')
            uses.append(f'<use href="#{gid}" x="{gx}"/>')
        op = f' fill-opacity="{opacity}"' if opacity is not None else ""
        self.body.append(
            f'<g fill="{fill}"{op} transform="translate({x:.1f} {y:.1f}) scale({k:.5f})"{attrs}>'
            + "".join(uses) + "</g>"
        )
        return total * k

    def render(self):
        css = "".join(self.css)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}" role="img" aria-labelledby="title desc">'
            f'<title id="title">{escape(self.title)}</title><desc id="desc">{escape(self.desc)}</desc>'
            + (f"<style>{css}</style>" if css else "")
            + "<defs>" + "".join(self.defs) + "</defs>"
            + "".join(self.body)
            + "</svg>"
        )

    def save(self, path):
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.render())
