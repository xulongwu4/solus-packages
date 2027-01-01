import sys
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
# At font_size 20.8: "0" is the cursor and the space is as wide as one typed dot takes
def box(w):
    p=TTGlyphPen(None); p.moveTo((0,-200)); p.lineTo((0,800)); p.lineTo((w,800)); p.lineTo((w,-200)); p.closePath(); return p.glyph()
f=FontBuilder(1000,isTTF=True)
f.setupGlyphOrder([".notdef","space","zero"])
f.setupCharacterMap({32:"space",48:"zero"})
f.setupGlyf({".notdef":box(90),"space":TTGlyphPen(None).glyph(),"zero":box(90)})
f.setupHorizontalMetrics({".notdef":(90,0),"space":(525,0),"zero":(90,0)})
f.setupHorizontalHeader(ascent=800,descent=-200)
f.setupNameTable({"familyName":"Slick Caret","styleName":"Regular","uniqueFontIdentifier":"SlickCaret","fullName":"Slick Caret","psName":"SlickCaret-Regular","version":"Version 1.0"})
f.setupOS2(sTypoAscender=800,sTypoDescender=-200,sTypoLineGap=0,usWinAscent=800,usWinDescent=200)
f.setupPost()
f.save(sys.argv[1])
