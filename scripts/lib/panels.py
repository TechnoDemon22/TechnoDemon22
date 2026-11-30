"""Renderers for each image on the profile."""
from . import led
from .svg import Doc, medium, regular, semibold

INK = "#e7e3da"       # silkscreen paint
INK_DIM = "#9a968e"
INK_FAINT = "#6c6964"
LINE = "#34343a"

MOTION_CSS = (
    "@keyframes on{0%{opacity:0}6%{opacity:1}100%{opacity:1}}"
    ".on{animation:on 1.1s cubic-bezier(.2,.8,.2,1) both}"
    "@keyframes fl{0%,93%,100%{opacity:1}93.4%{opacity:.08}94.2%{opacity:.85}94.8%{opacity:0}96.5%{opacity:1}}"
    ".fl{animation:fl 9s 3.5s steps(1,end) infinite}"
    "@media (prefers-reduced-motion:reduce){.on,.fl,.scan{animation:none!important}}"
)


def faceplate(doc, w, h, rx=28, uid="fp"):
    """Anodized graphite panel with a fine grain and a lit top edge."""
    doc.define(
        f'<linearGradient id="{uid}-body" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#28282d"/><stop offset="1" stop-color="#1c1c20"/></linearGradient>',
        f'<filter id="{uid}-grain" x="0" y="0" width="100%" height="100%">'
        f'<feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="11" stitchTiles="stitch"/>'
        f'<feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  .16 0 0 0 -.05"/>'
        f'<feComposite in2="SourceGraphic" operator="in"/></filter>',
        f'<linearGradient id="{uid}-edge" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#fff" stop-opacity=".13"/><stop offset=".04" stop-color="#fff" stop-opacity="0"/>'
        f'<stop offset=".97" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".35"/>'
        f'</linearGradient>',
    )
    doc.add(
        f'<rect width="{w}" height="{h}" rx="{rx}" fill="url(#{uid}-body)"/>',
        f'<rect width="{w}" height="{h}" rx="{rx}" fill="#000" filter="url(#{uid}-grain)"/>',
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{rx - .5}" fill="none" '
        f'stroke="url(#{uid}-edge)" stroke-width="1.5"/>',
    )


def hero(cfg):
    name = cfg["display_name"]
    W = 1280
    M = 44                     # faceplate margin
    pitch = 13.6
    cells, text_w = led.text_cells(name)
    rows = max(r for _, r in cells) + 1
    pad_c, pad_r = 3, 2
    cols = int((W - 2 * M - 16) // pitch)
    rows_total = rows + 2 * pad_r
    win_w = cols * pitch + 16
    win_h = rows_total * pitch + 16
    win_x, win_y = (W - win_w) / 2, M
    mx, my = win_x + 8, win_y + 8          # matrix origin
    left = (cols - text_w) // 2
    cells = [(c + left, r + pad_r) for c, r in cells]

    text_top = win_y + win_h
    H = int(text_top + 142)
    doc = Doc(W, H, f"{name}", cfg["hero"]["tagline"])
    doc.style(MOTION_CSS)
    faceplate(doc, W, H)
    led.define(doc, pitch)
    led.window(doc, win_x, win_y, win_w, win_h)
    pid = led.off_pattern(doc, pitch, mx, my)
    doc.add(f'<rect x="{mx}" y="{my}" width="{cols * pitch:.1f}" height="{rows_total * pitch:.1f}" fill="url(#{pid})"/>')

    # the flickering dot: a dot on the left stroke of the second-to-last bowl
    flick = _pick_flicker(cells)
    sweep = 1100
    led.matrix(doc, cells, mx, my, pitch, sweep_ms=sweep, flicker=flick)

    # power-on scan beam, clipped to the window
    doc.define(
        f'<clipPath id="win"><rect x="{win_x}" y="{win_y}" width="{win_w}" height="{win_h}" rx="14"/></clipPath>',
        '<linearGradient id="beam" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ff5a3c" stop-opacity="0"/>'
        '<stop offset=".75" stop-color="#ff5a3c" stop-opacity=".22"/><stop offset="1" stop-color="#ffb4a2" stop-opacity=".5"/></linearGradient>',
    )
    x0 = mx + left * pitch - 90
    dist = text_w * pitch + 90
    doc.style(
        "@keyframes scan{0%{opacity:0;transform:translateX(0)}8%{opacity:1}88%{opacity:1}"
        f"100%{{opacity:0;transform:translateX({dist:.0f}px)}}}}"
        f".scan{{animation:scan {sweep + 150}ms linear both}}"
    )
    doc.add(
        f'<g clip-path="url(#win)"><rect class="scan" x="{x0:.1f}" y="{win_y}" width="90" height="{win_h}" '
        f'fill="url(#beam)" opacity="0"/></g>'
    )
    led.glass(doc, win_x, win_y, win_w, win_h)

    t = cfg["hero"]
    y1 = text_top + 62
    doc.text(medium(), t["tagline"], win_x + 4, y1, 36, INK)
    doc.text(regular(), t["subline"], win_x + 4, y1 + 44, 24, INK_DIM)
    if t.get("status"):
        right = win_x + win_w - 4
        w = doc.text(medium(), t["status"], right, y1 + 44, 24, INK, anchor="end")
        led.indicator(doc, right - w - 20, y1 + 44 - 8, r=6)
    return doc


def _pick_flicker(cells):
    """Choose a dot in the middle of the word so the flicker reads as a fault."""
    by_col = sorted({c for c, _ in cells})
    target = by_col[int(len(by_col) * 0.7)]
    rows = sorted(r for c, r in cells if c == target)
    return target, rows[len(rows) // 2]


# --------------------------------------------------------------------------
# project cards

def _star(cx, cy, r, fill):
    import math
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}"/>'


def _area_row(doc, x, y, area, size):
    led.indicator(doc, x + 6, y - size * 0.34, r=5)
    doc.text(medium(), area, x + 22, y, size, INK_DIM)


def _stars(doc, right, y, stars, size):
    if not stars:
        return 0
    w = doc.text(medium(), str(stars), right, y, size, INK_DIM, anchor="end")
    doc.add(_star(right - w - 14, y - size * 0.36, size * 0.42, INK_DIM))
    return w + 34


WARNINGS = []


def _clip(lines, n, font, size, width, what, where="in profile.toml"):
    """Keep at most n lines; note it so the build can say what to shorten."""
    if len(lines) <= n:
        return lines
    WARNINGS.append(f"{what} is too long and was cut off; shorten it {where}")
    return lines[: n - 1] + [font.fit(" ".join(lines[n - 1:]), size, width)]


def _credit(item, user):
    owner = item["repo"].split("/")[0]
    return item.get("credit") or ("" if owner == user else owner)


def flagship(item, meta, user):
    W, pad = 1280, 52
    reg, med, sb = regular(), medium(), semibold()
    lines = reg.wrap(item["summary"], 27, W - 2 * pad - 140)
    y_title = 132
    y_desc = y_title + 54
    y_pipe = y_desc + (len(lines) - 1) * 38 + 72
    stages = item.get("pipeline", [])
    y_tech = y_pipe + (142 if stages else 0) + 40
    H = int(y_tech + 46)
    alt = f'{item["title"]}: {item["summary"]}'
    doc = Doc(W, H, item["title"], alt)
    faceplate(doc, W, H, rx=24)
    led.define(doc, 10)

    _area_row(doc, pad, 64, item["area"], 22)
    credit = _credit(item, user)
    if credit:
        doc.text(reg, credit, W - pad, 64, 22, INK_FAINT, anchor="end")
    doc.text(sb, item["title"], pad, y_title, 50, INK)
    for i, ln in enumerate(lines):
        doc.text(reg, ln, pad, y_desc + i * 38, 27, INK_DIM)

    if stages:
        n = len(stages)
        col = (W - 2 * pad) / n
        ys = y_pipe
        x_first, x_last = pad + 7, pad + (n - 1) * col + 7
        doc.add(f'<line x1="{x_first}" y1="{ys}" x2="{x_last}" y2="{ys}" stroke="{LINE}" stroke-width="2"/>')
        for i, (name, detail) in enumerate(stages):
            x = pad + i * col
            led.indicator(doc, x + 7, ys, r=6)
            doc.text(med, name, x, ys + 50, 24, INK)
            for j, ln in enumerate(_clip(reg.wrap(detail, 20, col - 22), 2, reg, 20, col - 22,
                                         f'{item["title"]} pipeline step "{name}"')):
                doc.text(reg, ln, x, ys + 80 + j * 26, 20, INK_DIM)

    tech = ", ".join(item.get("tech", []))
    used = _stars(doc, W - pad, y_tech, meta.get("stars", 0), 22)
    doc.text(med, med.fit(tech, 22, W - 2 * pad - used), pad, y_tech, 22, INK_FAINT)
    return doc


def module(item, meta, user, side=None, gutter=28, full=False):
    """A project card. side="left"/"right" bakes half the gutter into the image,
    so two cards at 49.9% width sit flush with the full-width cards. full=True
    draws a lone card across the whole row, with the same type sizes."""
    reg, med, sb = regular(), medium(), semibold()
    W, H, pad = (1280, 0, 40) if full else (640, 344, 40)
    if full:
        n = len(reg.wrap(item["summary"], 24, W - 2 * pad))
        H = 170 + 34 * (min(n, 3) - 1) + 100
    Wp = W - (gutter // 2 if side else 0)
    dx = gutter // 2 if side == "right" else 0
    alt = f'{item["title"]}: {item["summary"]}'
    doc = Doc(W, H, item["title"], alt)
    led.define(doc, 10)
    doc.add(f'<g transform="translate({dx} 0)">')
    faceplate(doc, Wp, H, rx=22)

    _area_row(doc, pad, 58, item["area"], 21)
    credit = _credit(item, user)
    if credit:
        doc.text(reg, credit, Wp - pad, 58, 21, INK_FAINT, anchor="end")
    doc.text(sb, sb.fit(item["title"], 40, Wp - 2 * pad), pad, 122, 40, INK)
    lines = _clip(reg.wrap(item["summary"], 24, Wp - 2 * pad), 3, reg, 24, Wp - 2 * pad,
                  f'{item["title"]} summary',
                  "in the repo's description on GitHub" if item.get("auto") else "in profile.toml")
    for i, ln in enumerate(lines):
        doc.text(reg, ln, pad, 170 + i * 34, 24, INK_DIM)
    tech = ", ".join(item.get("tech", []))
    used = _stars(doc, Wp - pad, H - 40, meta.get("stars", 0), 21)
    doc.text(med, med.fit(tech, 21, Wp - 2 * pad - used), pad, H - 40, 21, INK_FAINT)
    doc.add("</g>")
    return doc


# --------------------------------------------------------------------------
# in the works

def works(items, order, title="In the works", note="Not on GitHub yet"):
    W, pad, gutter = 1280, 52, 36
    reg, med, sb = regular(), medium(), semibold()
    areas = [a for a in order if any(i["area"] == a for i in items)]
    n = len(areas)
    cw = (W - 2 * pad - (n - 1) * gutter) / n
    y_head = 142
    # measure columns first
    cols = []
    for a in areas:
        y, rows = y_head + 58, []
        for it in [i for i in items if i["area"] == a]:
            lines = reg.wrap(it["summary"], 21, cw)
            rows.append((it, y, lines))
            y += 32 + len(lines) * 29 + 30
        cols.append((a, rows, y))
    H = int(max(c[2] for c in cols) + 10)
    alt = f"{title}, {note[:1].lower() + note[1:]}. " + " ".join(f'{i["name"]} ({i["area"]}): {i["summary"]}' for i in items)
    doc = Doc(W, H, title, alt)
    faceplate(doc, W, H, rx=24)
    led.define(doc, 10)
    doc.text(sb, title, pad, 76, 34, INK)
    doc.text(reg, note, W - pad, 76, 22, INK_FAINT, anchor="end")
    for k, (a, rows, _) in enumerate(cols):
        x = pad + k * (cw + gutter)
        _area_row(doc, x, y_head, a, 22)
        doc.add(f'<line x1="{x}" y1="{y_head + 20}" x2="{x + cw:.1f}" y2="{y_head + 20}" stroke="{LINE}" stroke-width="1.5"/>')
        for it, y, lines in rows:
            doc.text(sb, sb.fit(it["name"], 27, cw), x, y, 27, INK)
            for j, ln in enumerate(lines):
                doc.text(reg, ln, x, y + 32 + j * 29, 21, INK_DIM)
    return doc


# --------------------------------------------------------------------------
# back panel: spec label + code-by-language meters

STICKER = "#cfcbc2"
STICKER_INK = "#1d1c1a"
STICKER_DIM = "#5b5852"


def backpanel(cfg, langs, updated, user):
    from . import barcode
    W, pad = 1280, 44
    reg, med, sb = regular(), medium(), semibold()
    stack = cfg["stack"]
    label = cfg.get("label", {})

    # sticker geometry
    sx, sy, sw = pad, pad, 700
    val_x = sx + 32 + 146
    val_w = sx + sw - 32 - val_x
    rows, y = [], sy + 124
    for k, v in stack.items():
        lines = reg.wrap(v, 21, val_w)
        rows.append((k, y, lines))
        y += len(lines) * 28 + 16
    y_rule2 = y + 4
    sh = int(y_rule2 - sy + 96)

    # meter geometry: one LED bar-graph window, labels left, percents right
    top = langs["top"]
    mx = sx + sw + 48
    right = W - pad - 6
    lab_w, pct_w, row_h = 124, 66, 48
    seg_w, gap, seg_h = 12, 5, 22
    win_x = mx + lab_w
    seg_n = int((right - pct_w - win_x - 24 + gap) // (seg_w + gap))
    win_w = seg_n * (seg_w + gap) - gap + 24
    rows_top = sy + 132
    win_y = rows_top - 17 - 13
    win_h = (max(len(top), 1) - 1) * row_h + seg_h + 26
    notes_y = max(sy + sh - 52, win_y + win_h + 48)
    H = int(max(sy + sh, notes_y + 28) + pad)

    alt = ("Stack. " + " ".join(f"{k}: {v}." for k, v in stack.items())
           + " Code by language: " + ", ".join(f"{n} {p or '<1'}%" for n, p in top) + ".")
    doc = Doc(W, H, "Stack and code by language", alt)
    faceplate(doc, W, H, rx=24)
    led.define(doc, 10)
    led.define_segments(doc)

    # the sticker
    doc.define(
        '<linearGradient id="paper" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#d8d4cb"/>'
        f'<stop offset="1" stop-color="{STICKER}"/></linearGradient>'
    )
    doc.add(
        f'<rect x="{sx}" y="{sy + 2}" width="{sw}" height="{sh}" rx="10" fill="#000" fill-opacity=".45"/>',
        f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="10" fill="url(#paper)"/>',
    )
    ix = sx + 32
    doc.text(sb, f"@{user}", ix, sy + 62, 30, STICKER_INK)
    if label.get("model"):
        doc.text(med, label["model"], sx + sw - 32, sy + 62, 21, STICKER_DIM, anchor="end")
    doc.add(f'<rect x="{ix}" y="{sy + 86}" width="{sw - 64}" height="2" fill="{STICKER_INK}"/>')
    for k, yy, lines in rows:
        doc.text(med, k, ix, yy, 19, STICKER_DIM)
        for j, ln in enumerate(lines):
            doc.text(reg, ln, val_x, yy + j * 28, 21, STICKER_INK)
    doc.add(f'<rect x="{ix}" y="{y_rule2}" width="{sw - 64}" height="1.5" fill="{STICKER_INK}"/>')
    if label.get("barcode"):
        g, _ = barcode.bars(label["barcode"], ix, y_rule2 + 22, 46, 1.6, STICKER_INK)
        doc.add(g)
    side_text = label.get("origin") or label.get("barcode", "")
    if side_text:
        doc.text(med, side_text, sx + sw - 32, y_rule2 + 54, 20, STICKER_INK, anchor="end",
                 tracking=60 if not label.get("origin") else 0)

    # the meters
    doc.text(sb, "Code by language", mx, sy + 62, 30, INK)
    if top:
        led.window(doc, win_x, win_y, win_w, win_h, rx=8)
        for i, (name, pct) in enumerate(top):
            yy = rows_top + i * row_h
            doc.text(reg, reg.fit(name, 21, lab_w - 14), mx, yy, 21, INK)
            led.meter(doc, win_x + 12, yy - 17, seg_n, max(1, round(seg_n * pct / 100)), seg_w, seg_h, gap)
            doc.text(med, f"{pct}%" if pct else "<1%", right, yy, 21, INK_DIM, anchor="end")
        led.glass(doc, win_x, win_y, win_w, win_h, rx=8)
    doc.text(reg, f'Across {langs["repos"]} public repos, measured by GitHub', mx, notes_y, 19, INK_FAINT)
    doc.text(reg, f"Updated {updated}", mx, notes_y + 28, 19, INK_FAINT)
    return doc
