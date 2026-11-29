"""Code 128 (set B) barcode as SVG bars. Scannable."""

PATTERNS = (
    "212222 222122 222221 121223 121322 131222 122213 122312 132212 221213 "
    "221312 231212 112232 122132 122231 113222 123122 123221 223211 221132 "
    "221231 213212 223112 312131 311222 321122 321221 312212 322112 322211 "
    "212123 212321 232121 111323 131123 131321 112313 132113 132311 211313 "
    "231113 231311 112133 112331 132131 113123 113321 133121 313121 211331 "
    "231131 213113 213311 213131 311123 311321 331121 312113 312311 332111 "
    "314111 221411 431111 111224 111422 121124 121421 141122 141221 112214 "
    "112412 122114 122411 142112 142211 241211 221114 413111 241112 134111 "
    "111242 121142 121241 114212 124112 124211 411212 421112 421211 212141 "
    "214121 412121 111143 111341 131141 114113 114311 411113 411311 113141 "
    "114131 311141 411131 211412 211214 211232 2331112"
).split()
START_B, STOP = 104, 106


def modules(data):
    """Return the module widths (bar, space, bar, ...) for data in Code 128 B."""
    codes = [START_B] + [ord(c) - 32 for c in data]
    if any(not 0 <= c < 95 for c in codes[1:]):
        raise ValueError("Code 128 B covers printable ASCII only")
    check = (codes[0] + sum(i * c for i, c in enumerate(codes[1:], 1))) % 103
    widths = []
    for c in codes + [check, STOP]:
        widths.extend(int(d) for d in PATTERNS[c])
    return widths


def bars(data, x, y, height, module_w, fill):
    out, cx = [], x
    for i, wdt in enumerate(modules(data)):
        if i % 2 == 0:
            out.append(f'<rect x="{cx:.2f}" y="{y}" width="{wdt * module_w:.2f}" height="{height}"/>')
        cx += wdt * module_w
    return f'<g fill="{fill}">' + "".join(out) + "</g>", cx - x
