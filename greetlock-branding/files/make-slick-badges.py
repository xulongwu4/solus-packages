# Makes slick-badges.ttf: a font that shows the name of a session as its slick-greeter badge.
# uv run --no-project --with fonttools --with skia-pathops python make-slick-badges.py slick-badges.ttf
import sys
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from fontTools.misc.transform import Transform
from math import radians
from pathops import Path, PathOp, LineCap, LineJoin, op

DISC = "M11 0A11 11 0 0 1 11 22A11 11 0 0 1 11 0Z"

def path(d, stroke=0, cap=LineCap.BUTT_CAP, turn=None):
    p = Path()
    pen = p.getPen(glyphSet=None)
    parse_path(d, TransformPen(pen, turn) if turn else pen)
    if stroke:
        p.stroke(stroke, cap, LineJoin.MITER_JOIN, 4)
        p.convertConicsToQuads()
        p.simplify()
    return p

def union(a, b): return op(a, b, PathOp.UNION)
def cut(a, b): return op(a, b, PathOp.DIFFERENCE)

# The same shapes as in /usr/share/slick-greeter/badges/drift.svg
turn = Transform().translate(11, 8).rotate(radians(-9)).translate(-11, -8)
window = path("M7.4 3.4H14.6A1.4 1.4 0 0 1 16 4.8V12A1.4 1.4 0 0 1 14.6 13.4H7.4A1.4 1.4 0 0 1 6 12V4.8A1.4 1.4 0 0 1 7.4 3.4Z", turn=turn)
line = path("M6 6.4H16", 1, turn=turn)
river = "M0 13.8C4 11.6 7.5 11.8 11 13.2S18 14.6 22 12.4V22H0Z"
river = union(path(river), path(river, 2.4))
holes = cut(cut(window, line), river)
for wave in ("M4 13.5C6.3 12.3 8.7 12.5 11 13.5S15.7 14.7 18 13.5", "M6 17C7.7 16.1 9.3 16.3 11 17S14.3 17.9 16 17"):
    holes = union(holes, path(wave, 1.6, LineCap.ROUND_CAP))
drift = cut(path(DISC), holes)

# slick-greeter's own badges/budgie-desktop.svg
budgie = cut(path(DISC), path("M 13.574219,5.4882812 c 2.74607,-0.041314 5.036575,2.1752751 5.271484,5.1484378 -0.04804,1.9931 -1.087288,3.716228 -2.431641,4.986328 -1.227311,1.1596 -2.997113,1.742531 -4.671874,1.957031 -1.328431,0.1702 -2.7288236,-0.08216 -3.976563,-0.568359 -1.1774036,-0.4592 -2.2874631,-1.200085 -3.125,-2.146485 C 4.0667283,14.216734 3.6408371,13.403247 3.4414062,12.560547 3.1679818,11.405147 3.4941406,9 3.4941406,9 c 0,0 1.6115416,1.970298 2.6199777,1.926898 C 8.8703306,10.315398 9.1250746,6.4677375 12.375,5.6484375 12.781241,5.546025 13.181923,5.4941832 13.574219,5.4882812 Z"))

# One em is 22 units of the SVG, so a label of size 22 shows it as large as slick-greeter does
EM, UP = 2200, 1700
def glyph(p):
    pen = TTGlyphPen(None)
    p.draw(TransformPen(Cu2QuPen(pen, 1), (EM / 22, 0, 0, -EM / 22, 0, UP)))
    return pen.glyph()

names = {i: f"c{i}" for i in range(32, 127)}
glyphs = {n: TTGlyphPen(None).glyph() for n in [".notdef", *names.values(), "empty"]}
# A session without a badge here: a plain disc for each capital letter
for i in range(65, 91):
    glyphs[names[i]] = glyph(path(DISC))
glyphs |= {"drift": glyph(drift), "budgie": glyph(budgie)}
wide = {n: EM if g.numberOfContours else 0 for n, g in glyphs.items()}

f = FontBuilder(EM, isTTF=True)
f.setupGlyphOrder(list(glyphs))
f.setupCharacterMap(names)
f.setupGlyf(glyphs)
f.setupHorizontalMetrics({n: (w, 0) for n, w in wide.items()})
f.setupHorizontalHeader(ascent=UP, descent=UP - EM)
f.setupNameTable({"familyName": "Slick Badges", "styleName": "Regular", "uniqueFontIdentifier": "SlickBadges", "fullName": "Slick Badges", "psName": "SlickBadges-Regular", "version": "Version 1.0"})
f.setupOS2(sTypoAscender=UP, sTypoDescender=UP - EM, sTypoLineGap=0, usWinAscent=UP, usWinDescent=EM - UP)
f.setupPost()
letters = lambda word: " ".join(f"c{ord(c)}" for c in word)
# Word by word, as programs may shape each word on its own
addOpenTypeFeaturesFromString(f.font, f"""
languagesystem DFLT dflt;
languagesystem latn dflt;
feature liga {{
    sub {letters("Drift")} by drift;
    sub {letters("Budgie")} by budgie;
    sub {letters("Desktop")} by empty;
}} liga;
""")
f.save(sys.argv[1])
