# Draws the two game fonts from scratch. Run: python make_fonts.py <output folder>
import sys
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

OUT = sys.argv[1]

def build(name, glyphs, upm=1000, ascent=900):
    """glyphs: char -> (advance, list of polygons)"""
    order = [".notdef", "space"] + [f"g{ord(c):04x}" for c in glyphs]
    outlines, metrics = {}, {".notdef": (500, 0), "space": (500, 0)}
    for g in (".notdef", "space"):
        outlines[g] = TTGlyphPen(None).glyph()
    for c, (advance, polygons) in glyphs.items():
        pen = TTGlyphPen(None)
        for poly in polygons:
            area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1]))
            pts = poly if area < 0 else poly[::-1]   # TrueType fills clockwise outlines
            pen.moveTo(pts[0])
            for p in pts[1:]: pen.lineTo(p)
            pen.closePath()
        g = f"g{ord(c):04x}"
        outlines[g] = pen.glyph()
        metrics[g] = (advance, min((p[0] for poly in polygons for p in poly), default=0))
    fb = FontBuilder(upm, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap({32: "space", **{ord(c): f"g{ord(c):04x}" for c in glyphs}})
    fb.setupGlyf(outlines)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=ascent, descent=-150)
    fb.setupNameTable({"familyName": name, "styleName": "Regular"})
    fb.setupOS2(sTypoAscender=ascent, sTypoDescender=-150, usWinAscent=ascent, usWinDescent=150, sCapHeight=700)
    fb.setupPost()
    fb.save(f"{OUT}/fnt_{name}.ttf")

# seven segment digits
W, H, T, G = 420, 760, 86, 9
def seg_h(y): h = T / 2; return [(h + G, y), (T + G, y + h), (W - T - G, y + h), (W - h - G, y), (W - T - G, y - h), (T + G, y - h)]
def seg_v(x, y0, y1): h = T / 2; return [(x, y0 + G), (x + h, y0 + h + G), (x + h, y1 - h - G), (x, y1 - G), (x - h, y1 - h - G), (x - h, y0 + h + G)]
t, m, b, l, r = H - T / 2, H / 2, T / 2, T / 2, W - T / 2
SEG = {"a": seg_h(t), "g": seg_h(m), "d": seg_h(b), "f": seg_v(l, m, t), "b": seg_v(r, m, t), "e": seg_v(l, b, m), "c": seg_v(r, b, m)}
slant = lambda poly, dx: [(round(x + y * .10 + dx), round(y)) for x, y in poly]
digits = {str(i): (560, [slant(SEG[s], 45) for s in segs]) for i, segs in enumerate("abcdef bc abged abgcd fgbc afgcd afgedc abc abcdefg abcdfg".split())}
sq = lambda y: [(80, y), (80 + T, y), (80 + T, y + T), (80, y + T)]
digits[":"] = (260, [slant(sq(180), 0), slant(sq(500), 0)])
build("seven-segment", digits)

# 5x7 pixel capitals
ROWS = {
"A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
"C": "01110 10001 10000 10000 10000 10001 01110", "D": "11110 10001 10001 10001 10001 10001 11110",
"E": "11111 10000 10000 11110 10000 10000 11111", "F": "11111 10000 10000 11110 10000 10000 10000",
"G": "01110 10001 10000 10111 10001 10001 01110", "H": "10001 10001 10001 11111 10001 10001 10001",
"I": "01110 00100 00100 00100 00100 00100 01110", "J": "00111 00010 00010 00010 00010 10010 01100",
"K": "10001 10010 10100 11000 10100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111",
"M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 11001 10101 10011 10001 10001 10001",
"O": "01110 10001 10001 10001 10001 10001 01110", "P": "11110 10001 10001 11110 10000 10000 10000",
"Q": "01110 10001 10001 10001 10101 10010 01101", "R": "11110 10001 10001 11110 10100 10010 10001",
"S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
"U": "10001 10001 10001 10001 10001 10001 01110", "V": "10001 10001 10001 10001 10001 01010 00100",
"W": "10001 10001 10001 10101 10101 11011 10001", "X": "10001 10001 01010 00100 01010 10001 10001",
"Y": "10001 10001 01010 00100 00100 00100 00100", "Z": "11111 00001 00010 00100 01000 10000 11111",
".": "00000 00000 00000 00000 00000 01100 01100", "/": "00001 00001 00010 00100 01000 10000 10000",
"-": "00000 00000 00000 11111 00000 00000 00000", "'": "00100 00100 01000 00000 00000 00000 00000"}
def pixels(rows):
    polys = []
    for y, row in enumerate(rows.split()):
        x = 0
        while x < 5:
            if row[x] == "0": x += 1; continue
            x0 = x
            while x < 5 and row[x] == "1": x += 1
            top = (7 - y) * 100
            polys.append([(x0 * 100, top - 100), (x * 100, top - 100), (x * 100, top), (x0 * 100, top)])
    return polys
build("pixel", {c: (600, pixels(v)) for c, v in ROWS.items()})
