import os, math
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import cairosvg

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = HERE
FONT_DIR = os.path.join(HERE, "fonts")
os.makedirs(OUT + "/svg", exist_ok=True)
os.makedirs(OUT + "/png", exist_ok=True)

RED, YEL, IND = "#E5383B", "#E9F500", "#3E42BE"
DARK, WHITE = "#16181D", "#FFFFFF"
GHOST_L, GHOST_D = "#B9BECA", "#5A6070"

# ---------- symbol: elements flying in and assembling into a column ----------
import colorsys
def mix(c1, c2, t):
    c1=[int(c1[i:i+2],16) for i in (1,3,5)]; c2=[int(c2[i:i+2],16) for i in (1,3,5)]
    return "#%02X%02X%02X" % tuple(round(a+(b-a)*t) for a,b in zip(c1,c2))

NEL = 5                       # elements per row (last = assembled)
ROWCOL = [RED, YEL, IND]      # top -> bottom
PALE = ["#F7B7A8", "#FFF3A0", "#D6CDEE"]
SYM_W, SYM_H = 2.2, 1.0      # aspect of symbol box

def panel(cx, cy, w, h, shear, rot):
    # parallelogram: left edge vertical-ish, right edge shifted by shear, then rotated
    pts=[(-w/2,-h/2-shear/2),(w/2,-h/2+shear/2),(w/2,h/2+shear/2),(-w/2,h/2-shear/2)]
    c,s_=math.cos(rot),math.sin(rot)
    return [(cx+x*c-y*s_, cy+x*s_+y*c) for x,y in pts]

def symbol_geom():
    els=[]  # (row, t, pts)
    S=0.29           # final square size
    gap=0.07
    xf=1.0-S/2       # final column x (box width 1 normalised later)
    for r in range(3):
        yf=0.5+(r-1)*(S+gap)
        for i in range(NEL):
            t=i/(NEL-1)
            e=t*t*(3-2*t)
            cx=0.10+(xf-0.10)*(i/(NEL-1))**0.95
            cy=yf+(1-e)*(r-1)*0.17 - (1-e)*0.12
            w=S*(0.42+0.58*e)
            h=S*(1.0-0.08*(1-e))
            shear=-S*0.42*(1-e)
            rot=math.radians(-14*(1-e))
            els.append((r,t,panel(cx*SYM_W, cy, w, h, shear, rot)))
    return els

def symbol(size, ox, oy, mode, height=None):
    """size = width of symbol box; height = size/SYM_W*SYM_H"""
    els=symbol_geom()
    xs=[p[0] for _,_,q in els for p in q]; ys=[p[1] for _,_,q in els for p in q]
    H=size*SYM_H/SYM_W
    sc=min(size/(max(xs)-min(xs)), H/(max(ys)-min(ys)))*0.98
    cx=(max(xs)+min(xs))/2; cy=(max(ys)+min(ys))/2
    tr=lambda p:(ox+size/2+(p[0]-cx)*sc, oy+H/2+(p[1]-cy)*sc)
    out=[]
    r_=size*0.008
    for r,t,q in els:
        q=[tr(p) for p in q]
        if mode.startswith("color"):
            fill=mix(PALE[r],ROWCOL[r],t**0.8)
            op=""
        else:
            fill=DARK if mode=="black" else WHITE
            op=f' fill-opacity="{0.28+0.72*t**1.2:.2f}"'
        d="M"+" L".join(f"{x:.2f},{y:.2f}" for x,y in q)+" Z"
        p=f'<path d="{d}" fill="{fill}" stroke="{fill}" stroke-width="{r_:.2f}" stroke-linejoin="round"/>'
        if op: p=f'<g opacity="{0.28+0.72*t**1.2:.2f}">{p}</g>'
        out.append(p)
    return "\n".join(out)

# ---------- wordmark (outlined glyphs) ----------
# Fonts (OFL) from @fontsource, converted from WOFF2 to TTF, stored in ./fonts
FONT = TTFont(os.path.join(FONT_DIR, "space-grotesk-latin-700-normal.ttf"))
FONT_T = TTFont(os.path.join(FONT_DIR, "inter-latin-500-normal.ttf"))

def text_path(font, s, x, y, height, tracking=0.0):
    gs = font.getGlyphSet(); cmap = font.getBestCmap()
    upm = font["head"].unitsPerEm
    capH = getattr(font["OS/2"], "sCapHeight", 0) or upm * 0.7
    k = height / capH
    pen = SVGPathPen(gs)
    cx = x
    for ch in s:
        g = cmap[ord(ch)]
        tp = TransformPen(pen, (k, 0, 0, -k, cx, y))
        gs[g].draw(tp)
        cx += gs[g].width * k + tracking * height
    return pen.getCommands(), cx - tracking * height - x

def wordmark(x, y_base, cap, color, tagline=False, tcolor=None):
    d, w = text_path(FONT, "CALFEM", x, y_base, cap, tracking=0.06)
    s = f'<path d="{d}" fill="{color}"/>'
    if tagline:
        t = "COMPUTER AIDED LEARNING OF THE FINITE ELEMENT METHOD"
        th = cap * 0.17
        # fit tagline to wordmark width
        _, tw0 = text_path(FONT_T, t, 0, 0, th, tracking=0.12)
        th *= w / tw0
        dt, _ = text_path(FONT_T, t, x, y_base + cap * 0.42, th, tracking=0.12)
        s += f'\n<path d="{dt}" fill="{tcolor or color}"/>'
    return s, w

def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h:.0f}" '
            f'viewBox="0 0 {w:.1f} {h:.1f}">\n{body}\n</svg>\n')

MODES = {
    "farg-mork-text":  ("color-light", DARK),   # för ljus bakgrund
    "farg-vit-text":   ("color-dark", WHITE),   # för mörk bakgrund
    "svart":           ("black", DARK),
    "vit":             ("white", WHITE),
}

def save(name, content, png_w):
    p = f"{OUT}/svg/calfem-{name}.svg"
    open(p, "w", encoding="utf-8").write(content)
    cairosvg.svg2png(bytestring=content.encode(), write_to=f"{OUT}/png/calfem-{name}.png",
                     output_width=png_w)

for suffix, (mode, tcol) in MODES.items():
    # symbol only
    S = 700
    save(f"symbol-{suffix}", svg(S, S*SYM_H/SYM_W, symbol(S, 0, 0, mode)), 1400)
    # horizontal lockup
    S = 460
    SH = S*SYM_H/SYM_W
    cap = 86
    wm, ww = wordmark(S + 40, 0, cap, tcol)
    W = S + 40 + ww + 8
    body = symbol(S, 0, 0, mode) + "\n" + f'<g transform="translate(0,{SH/2 + cap/2:.1f})">{wm}</g>'
    save(f"horisontell-{suffix}", svg(W, SH, body), 2000)
    # horizontal with tagline
    wm, ww = wordmark(S + 40, 0, cap, tcol, tagline=True)
    body = symbol(S, 0, 0, mode) + "\n" + f'<g transform="translate(0,{SH/2 + cap/2 - 12:.1f})">{wm}</g>'
    save(f"horisontell-tagline-{suffix}", svg(W, SH, body), 2000)
    # stacked
    S = 440
    cap = 72
    wm, ww = wordmark(0, 0, cap, tcol)
    W = max(S, ww) + 20
    SH = S*SYM_H/SYM_W
    body = (f'<g transform="translate({(W-S)/2:.1f},0)">{symbol(S, 0, 0, mode)}</g>\n'
            f'<g transform="translate({(W-ww)/2:.1f},{SH + 40 + cap:.1f})">{wm}</g>')
    save(f"staplad-{suffix}", svg(W, SH + 40 + cap + 10, body), 1200)
print("done")
