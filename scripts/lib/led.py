"""Red LED hardware: an original dot-matrix typeface, LED windows and meters.

Glyph grid: cap height 9 dots (rows 0-8, baseline on row 8), x-height 6,
descenders reach row 10. Each glyph is (top_row, rows).
"""

PALETTE = {
    "window": "#130708",   # smoked red acrylic
    "off": "#290c0a",      # unlit LED
    "on": "#ff3a1f",       # lit LED
    "hot": "#fff0e8",      # hot core of a lit LED
    "glow": "#ff2a12",
}


def _g(top, art):
    return top, [r for r in art.strip().split("\n")]


GLYPHS = {
    "A": _g(0, ".#####.\n#.....#\n#.....#\n#.....#\n#######\n#.....#\n#.....#\n#.....#\n#.....#"),
    "B": _g(0, "######.\n#.....#\n#.....#\n#.....#\n######.\n#.....#\n#.....#\n#.....#\n######."),
    "C": _g(0, ".#####.\n#.....#\n#......\n#......\n#......\n#......\n#......\n#.....#\n.#####."),
    "D": _g(0, "#####..\n#....#.\n#.....#\n#.....#\n#.....#\n#.....#\n#.....#\n#....#.\n#####.."),
    "E": _g(0, "######\n#.....\n#.....\n#.....\n#####.\n#.....\n#.....\n#.....\n######"),
    "F": _g(0, "######\n#.....\n#.....\n#.....\n#####.\n#.....\n#.....\n#.....\n#....."),
    "G": _g(0, ".#####.\n#.....#\n#......\n#......\n#..####\n#.....#\n#.....#\n#.....#\n.#####."),
    "H": _g(0, "#.....#\n#.....#\n#.....#\n#.....#\n#######\n#.....#\n#.....#\n#.....#\n#.....#"),
    "I": _g(0, "###\n.#.\n.#.\n.#.\n.#.\n.#.\n.#.\n.#.\n###"),
    "J": _g(0, ".....#\n.....#\n.....#\n.....#\n.....#\n.....#\n#....#\n#....#\n.####."),
    "K": _g(0, "#.....#\n#....#.\n#...#..\n#..#...\n###....\n#..#...\n#...#..\n#....#.\n#.....#"),
    "L": _g(0, "#.....\n#.....\n#.....\n#.....\n#.....\n#.....\n#.....\n#.....\n######"),
    "M": _g(0, "#.......#\n##.....##\n#.#...#.#\n#..#.#..#\n#...#...#\n#.......#\n#.......#\n#.......#\n#.......#"),
    "N": _g(0, "#.....#\n##....#\n#.#...#\n#.#...#\n#..#..#\n#...#.#\n#...#.#\n#....##\n#.....#"),
    "O": _g(0, ".#####.\n#.....#\n#.....#\n#.....#\n#.....#\n#.....#\n#.....#\n#.....#\n.#####."),
    "P": _g(0, "######.\n#.....#\n#.....#\n#.....#\n######.\n#......\n#......\n#......\n#......"),
    "Q": _g(0, ".#####.\n#.....#\n#.....#\n#.....#\n#.....#\n#.....#\n#...#.#\n#....#.\n.####.#"),
    "R": _g(0, "######.\n#.....#\n#.....#\n#.....#\n######.\n#...#..\n#....#.\n#.....#\n#.....#"),
    "S": _g(0, ".#####.\n#.....#\n#......\n#......\n.#####.\n......#\n......#\n#.....#\n.#####."),
    "T": _g(0, "#######\n...#...\n...#...\n...#...\n...#...\n...#...\n...#...\n...#...\n...#..."),
    "U": _g(0, "#.....#\n#.....#\n#.....#\n#.....#\n#.....#\n#.....#\n#.....#\n#.....#\n.#####."),
    "V": _g(0, "#.....#\n#.....#\n#.....#\n#.....#\n.#...#.\n.#...#.\n..#.#..\n..#.#..\n...#..."),
    "W": _g(0, "#.......#\n#.......#\n#.......#\n#.......#\n#...#...#\n#...#...#\n#..#.#..#\n#.#...#.#\n.#.....#."),
    "X": _g(0, "#.....#\n#.....#\n.#...#.\n..#.#..\n...#...\n..#.#..\n.#...#.\n#.....#\n#.....#"),
    "Y": _g(0, "#.....#\n#.....#\n.#...#.\n..#.#..\n...#...\n...#...\n...#...\n...#...\n...#..."),
    "Z": _g(0, "#######\n......#\n.....#.\n....#..\n...#...\n..#....\n.#.....\n#......\n#######"),
    "a": _g(3, ".####.\n.....#\n.#####\n#....#\n#...##\n.###.#"),
    "b": _g(0, "#.....\n#.....\n#.....\n#.###.\n##...#\n#....#\n#....#\n##...#\n#.###."),
    "c": _g(3, ".####.\n#....#\n#.....\n#.....\n#....#\n.####."),
    "d": _g(0, ".....#\n.....#\n.....#\n.###.#\n#...##\n#....#\n#....#\n#...##\n.###.#"),
    "e": _g(3, ".####.\n#....#\n######\n#.....\n#....#\n.####."),
    "f": _g(0, "..###\n.#...\n.#...\n####.\n.#...\n.#...\n.#...\n.#...\n.#..."),
    "g": _g(3, ".###.#\n#...##\n#....#\n#....#\n#...##\n.###.#\n.....#\n.####."),
    "h": _g(0, "#.....\n#.....\n#.....\n#.###.\n##...#\n#....#\n#....#\n#....#\n#....#"),
    "i": _g(1, ".#.\n...\n##.\n.#.\n.#.\n.#.\n.#.\n###"),
    "j": _g(1, "...#\n....\n..##\n...#\n...#\n...#\n...#\n...#\n#..#\n.##."),
    "k": _g(0, "#....\n#....\n#....\n#...#\n#..#.\n###..\n#..#.\n#...#\n#...#"),
    "l": _g(0, "##.\n.#.\n.#.\n.#.\n.#.\n.#.\n.#.\n.#.\n###"),
    "m": _g(3, "#.##..##.\n##..##..#\n#...#...#\n#...#...#\n#...#...#\n#...#...#"),
    "n": _g(3, "#.###.\n##...#\n#....#\n#....#\n#....#\n#....#"),
    "o": _g(3, ".####.\n#....#\n#....#\n#....#\n#....#\n.####."),
    "p": _g(3, "#.###.\n##...#\n#....#\n#....#\n##...#\n#.###.\n#.....\n#....."),
    "q": _g(3, ".###.#\n#...##\n#....#\n#....#\n#...##\n.###.#\n.....#\n.....#"),
    "r": _g(3, "#.###\n##...\n#....\n#....\n#....\n#...."),
    "s": _g(3, ".#####\n#.....\n.####.\n.....#\n.....#\n#####."),
    "t": _g(1, ".#...\n.#...\n####.\n.#...\n.#...\n.#...\n.#..#\n..##."),
    "u": _g(3, "#....#\n#....#\n#....#\n#....#\n#...##\n.###.#"),
    "v": _g(3, "#...#\n#...#\n#...#\n.#.#.\n.#.#.\n..#.."),
    "w": _g(3, "#.....#\n#.....#\n#..#..#\n#..#..#\n#.#.#.#\n.#...#."),
    "x": _g(3, "#...#\n.#.#.\n..#..\n..#..\n.#.#.\n#...#"),
    "y": _g(3, "#....#\n#....#\n#....#\n#....#\n#...##\n.###.#\n.....#\n.####."),
    "z": _g(3, "######\n....#.\n...#..\n..#...\n.#....\n######"),
    "0": _g(0, ".####.\n#....#\n#....#\n#....#\n#....#\n#....#\n#....#\n#....#\n.####."),
    "1": _g(0, "..#..\n.##..\n#.#..\n..#..\n..#..\n..#..\n..#..\n..#..\n#####"),
    "2": _g(0, ".####.\n#....#\n.....#\n.....#\n....#.\n...#..\n..#...\n.#....\n######"),
    "3": _g(0, ".####.\n#....#\n.....#\n.....#\n..###.\n.....#\n.....#\n#....#\n.####."),
    "4": _g(0, "....#.\n...##.\n..#.#.\n.#..#.\n#...#.\n######\n....#.\n....#.\n....#."),
    "5": _g(0, "######\n#.....\n#.....\n#####.\n.....#\n.....#\n.....#\n#....#\n.####."),
    "6": _g(0, ".####.\n#.....\n#.....\n#####.\n#....#\n#....#\n#....#\n#....#\n.####."),
    "7": _g(0, "######\n.....#\n....#.\n...#..\n..#...\n..#...\n..#...\n..#...\n..#..."),
    "8": _g(0, ".####.\n#....#\n#....#\n#....#\n.####.\n#....#\n#....#\n#....#\n.####."),
    "9": _g(0, ".####.\n#....#\n#....#\n#....#\n.#####\n.....#\n.....#\n.....#\n.####."),
    "-": _g(4, "####"),
    ".": _g(8, "#"),
    ":": _g(3, "#\n.\n.\n.\n.\n#"),
    "!": _g(0, "#\n#\n#\n#\n#\n#\n#\n.\n#"),
    "?": _g(0, ".####.\n#....#\n.....#\n....#.\n...#..\n...#..\n...#..\n......\n...#.."),
    "_": _g(8, "#####"),
}
SPACE_W = 3


def text_cells(s, gap=1):
    """Lay out s in the dot font. Returns (cells, width) with cells as (col, row)."""
    cells, col = [], 0
    for i, ch in enumerate(s):
        if ch == " ":
            col += SPACE_W
            continue
        if ch not in GLYPHS:
            raise ValueError(f"LED font has no glyph for {ch!r}")
        top, rows = GLYPHS[ch]
        w = max(len(r) for r in rows)
        for r, line in enumerate(rows):
            for c, px in enumerate(line):
                if px == "#":
                    cells.append((col + c, top + r))
        col += w + (gap if i < len(s) - 1 else 0)
    return cells, col


def define(doc, pitch, uid="led"):
    """Gradients and the unlit-dot pattern, shared by everything on one canvas."""
    p = PALETTE
    doc.define(
        f'<radialGradient id="{uid}-halo"><stop offset="0" stop-color="{p["glow"]}" stop-opacity=".62"/>'
        f'<stop offset=".32" stop-color="{p["glow"]}" stop-opacity=".22"/>'
        f'<stop offset="1" stop-color="{p["glow"]}" stop-opacity="0"/></radialGradient>',
        f'<radialGradient id="{uid}-core" cx=".44" cy=".4" r=".6"><stop offset="0" stop-color="{p["hot"]}"/>'
        f'<stop offset=".22" stop-color="#ff8466"/><stop offset=".6" stop-color="{p["on"]}"/>'
        f'<stop offset="1" stop-color="#d91d0e"/></radialGradient>',
        f'<radialGradient id="{uid}-offg" cx=".45" cy=".4" r=".6"><stop offset="0" stop-color="#361210"/>'
        f'<stop offset="1" stop-color="{p["off"]}"/></radialGradient>',
        f'<linearGradient id="{uid}-glass" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#fff" stop-opacity=".045"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/></linearGradient>',
    )


def off_pattern(doc, pitch, ox, oy, uid="led", r_ratio=0.33):
    pid = f"{uid}-off-{int(pitch * 100)}"
    r = pitch * r_ratio
    doc.define(
        f'<pattern id="{pid}" width="{pitch}" height="{pitch}" patternUnits="userSpaceOnUse" x="{ox:.2f}" y="{oy:.2f}">'
        f'<circle cx="{pitch / 2:.2f}" cy="{pitch / 2:.2f}" r="{r:.2f}" fill="url(#{uid}-offg)"/></pattern>'
    )
    return pid


def window(doc, x, y, w, h, rx=14, uid="led"):
    """A smoked-acrylic display window recessed into the faceplate."""
    p = PALETTE
    doc.add(
        f'<rect x="{x - 3}" y="{y - 3}" width="{w + 6}" height="{h + 6}" rx="{rx + 3}" fill="#0c0c0e"/>',
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{p["window"]}"/>',
        f'<rect x="{x + 1}" y="{y + 1}" width="{w - 2}" height="{h - 2}" rx="{rx - 1}" fill="none" '
        f'stroke="#000" stroke-opacity=".55" stroke-width="2"/>',
    )


def glass(doc, x, y, w, h, rx=14, uid="led"):
    doc.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="url(#{uid}-glass)"/>')


def dot(cx, cy, pitch, uid="led", r_ratio=0.39, halo=1.25):
    return (
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{pitch * halo:.1f}" fill="url(#{uid}-halo)"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{pitch * r_ratio:.2f}" fill="url(#{uid}-core)"/>'
    )


def matrix(doc, cells, ox, oy, pitch, uid="led", sweep_ms=None, flicker=None):
    """Draw lit dots. With sweep_ms the display powers on column by column.

    flicker: (col, row) of one dot that drops out now and then.
    """
    by_col = {}
    for c, r in cells:
        by_col.setdefault(c, []).append(r)
    cols = sorted(by_col)
    span = (cols[-1] - cols[0]) or 1
    out = []
    for c in cols:
        parts = []
        for r in sorted(by_col[c]):
            cx, cy = ox + (c + 0.5) * pitch, oy + (r + 0.5) * pitch
            d = dot(cx, cy, pitch, uid)
            parts.append(f'<g class="fl">{d}</g>' if flicker == (c, r) else d)
        if sweep_ms:
            delay = int(sweep_ms * (c - cols[0]) / span)
            out.append(f'<g class="on" style="animation-delay:{delay}ms">' + "".join(parts) + "</g>")
        else:
            out.append("".join(parts))
    doc.add("<g>" + "".join(out) + "</g>")


def meter(doc, x, y, segments, lit, seg_w, seg_h, gap, uid="led"):
    """A horizontal LED bar graph (like a VU meter)."""
    p = PALETTE
    out = []
    for i in range(segments):
        sx = x + i * (seg_w + gap)
        if i < lit:
            out.append(
                f'<rect x="{sx - 3:.1f}" y="{y - 3:.1f}" width="{seg_w + 6:.1f}" height="{seg_h + 6:.1f}" rx="4" '
                f'fill="{p["glow"]}" fill-opacity=".14"/>'
                f'<rect x="{sx:.1f}" y="{y:.1f}" width="{seg_w:.1f}" height="{seg_h:.1f}" rx="1.5" fill="url(#{uid}-seg)"/>'
            )
        else:
            out.append(
                f'<rect x="{sx:.1f}" y="{y:.1f}" width="{seg_w:.1f}" height="{seg_h:.1f}" rx="1.5" fill="{p["off"]}"/>'
            )
    doc.add("".join(out))


def define_segments(doc, uid="led"):
    p = PALETTE
    doc.define(
        f'<linearGradient id="{uid}-seg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff7a62"/>'
        f'<stop offset=".5" stop-color="{p["on"]}"/><stop offset="1" stop-color="#d8261a"/></linearGradient>'
    )


def indicator(doc, cx, cy, r=7, uid="led"):
    """A single round panel LED (lit)."""
    p = PALETTE
    doc.add(
        f'<circle cx="{cx}" cy="{cy}" r="{r * 2.6:.1f}" fill="url(#{uid}-halo)"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r + 2}" fill="#0c0c0e"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{uid}-core)"/>'
    )
