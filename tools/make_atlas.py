"""Build a glyph atlas (outlines + advances + kerning) from a font file.

Dev-only tool. The atlas is committed to the repo so the renderer and the
GitHub Action need nothing beyond the Python standard library.

usage: python3 tools/make_atlas.py FONT.woff2 NAME OUT.json
"""
import io
import json
import sys

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

EXTRA = "–—‘’“”…•×™"
CHARS = [chr(c) for c in range(32, 127)] + [chr(c) for c in range(160, 256)] + list(EXTRA)
KERN_CHARS = [chr(c) for c in range(33, 127)] + list("‘’“”")
NO_LIGS = {"liga": False, "clig": False, "dlig": False, "calt": False}


def main(path, name, out):
    font = TTFont(path)
    buf = io.BytesIO()
    font.flavor = None
    font.save(buf)
    raw = buf.getvalue()

    cmap = font.getBestCmap()
    gs = font.getGlyphSet()
    hmtx = font["hmtx"]
    upm = font["head"].unitsPerEm
    os2 = font["OS/2"]

    glyphs = {}
    for ch in CHARS:
        gname = cmap.get(ord(ch))
        if gname is None:
            continue
        pen = SVGPathPen(gs, ntos=lambda v: str(round(v)))
        gs[gname].draw(TransformPen(pen, (1, 0, 0, -1, 0, 0)))  # y-down, baseline at 0
        glyphs[ch] = {"a": hmtx[gname][0], "d": pen.getCommands()}

    hbfont = hb.Font(hb.Face(hb.Blob(raw)))
    kern = {}
    present = [c for c in KERN_CHARS if c in glyphs]
    for a in present:
        for b in present:
            buf = hb.Buffer()
            buf.add_str(a + b)
            buf.guess_segment_properties()
            hb.shape(hbfont, buf, NO_LIGS)
            if len(buf.glyph_positions) != 2:
                continue
            total = sum(p.x_advance for p in buf.glyph_positions)
            delta = total - glyphs[a]["a"] - glyphs[b]["a"]
            if delta:
                kern[a + b] = delta

    atlas = {
        "name": name,
        "upm": upm,
        "ascender": os2.sTypoAscender,
        "descender": os2.sTypoDescender,
        "capHeight": getattr(os2, "sCapHeight", 0),
        "xHeight": getattr(os2, "sxHeight", 0),
        "glyphs": glyphs,
        "kern": kern,
    }
    with open(out, "w", encoding="utf-8") as f:
        json.dump(atlas, f, ensure_ascii=False, separators=(",", ":"))
    print(f"{name}: {len(glyphs)} glyphs, {len(kern)} kern pairs, upm {upm}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
