"""Drawing helpers shared by all banner figures."""
import math
from functools import lru_cache
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT/'starter/data/raw'
W, H = 480, 350
CARD, INK = '#fffdf8', '#1b1b2b'
def rgba(c, a): return f'rgba({int(c[1:3], 16)},{int(c[3:5], 16)},{int(c[5:7], 16)},{a:g})'
def tint(c, a): return rgba(area(c), min(1, 1.6*a))                       # a transparent area of a semantic colour
def ink(a): return rgba(INK, a) if a >= .3 else rgba('#8a7440', a*1.5)    # lines and text; warm sand for faint areas
FG, DIM, FAINT = INK, '#55556a', ink(.2)
PANEL, PAPER, EDGE, GROUND = ink(.055), '#f4eee1', '#cfc5b1', CARD        # quiet fill, window fill, window border, what lies under the figure
GOLD, GREEN, BLUE, RED = '#7f560a', '#24704f', '#3f659f', '#ab4733'     # highlight, correct, neutral data, wrong: for text and lines
SOFT = {GOLD: '#e2b55a', GREEN: '#7dbd9b', BLUE: '#86a8d6', RED: '#e39a88'}  # the same four as areas; text on them is INK
def area(c): return SOFT.get(c, c)
_n = 0

def page(name):
    def mark(f): f.page = name; return f
    return mark
def reset():
    global _n; _n = 0
def key(s, step=None):
    """Fade this group in after the previous one."""
    global _n
    _n += 1
    return f'<g class="hk" style="animation-delay:{.2 + .09 * (step or _n):.2f}s">{s}</g>'
def T(x, y, s, size=15, fill=FG, anchor='middle', mono=False, w=500):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{w}"{" class=mono" if mono else ""} xml:space="preserve">{escape(str(s))}</text>'
def R(x, y, w, h, fill=PANEL, stroke='none', r=4, sw=1.5, extra=''):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{area(fill)}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'
def L(x1, y1, x2, y2, c=FAINT, w=2, dash=''):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"{f" stroke-dasharray=%s%s%s" % (chr(34), dash, chr(34)) if dash else ""}/>'
def C(x, y, r, fill=BLUE, stroke='none', sw=1.5, extra=''):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{area(fill) if r >= 7 else fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'
def path(pts, c=BLUE, w=2.2, fill='none', dash='', close=False, extra=''):
    d = 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + ('Z' if close else '')
    return f'<path d="{d}" fill="{area(fill)}" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"{f" stroke-dasharray=%s%s%s" % (chr(34), dash, chr(34)) if dash else ""} {extra}/>'
def arrow(p, q, c=DIM, w=2, gap=0, bend=0, dash=''):
    dx, dy = q[0] - p[0], q[1] - p[1]; d = math.hypot(dx, dy); m = ((p[0]+q[0])/2 - dy/d*bend, (p[1]+q[1])/2 + dx/d*bend)
    def off(a, b, k):
        n = math.hypot(b[0]-a[0], b[1]-a[1]); return a[0]+(b[0]-a[0])/n*k, a[1]+(b[1]-a[1])/n*k
    s, tip = off(p, m, gap), off(q, m, gap); base = off(tip, m, 9); ux, uy = (tip[0]-base[0])/9, (tip[1]-base[1])/9
    return (f'<path d="M{s[0]:.1f} {s[1]:.1f}Q{m[0]:.1f} {m[1]:.1f} {base[0]:.1f} {base[1]:.1f}" fill="none" stroke="{c}" stroke-width="{w}"{f" stroke-dasharray=%s%s%s" % (chr(34), dash, chr(34)) if dash else ""}/>'
            f'<path d="M{tip[0]:.1f} {tip[1]:.1f}L{base[0]-uy*5:.1f} {base[1]+ux*5:.1f}L{base[0]+uy*5:.1f} {base[1]-ux*5:.1f}Z" fill="{c}"/>')
def tag(x, y, s, fg=FG, size=14, bg=GROUND):
    w = len(str(s))*size*.62 + 12
    return R(x-w/2, y-size*.78, w, size*1.56, bg, r=5) + T(x, y+size*.36, s, size, fg, mono=True, w=600)
def window(x, y, w, h):
    """An empty terminal or editor window."""
    return R(x, y, w, h, PAPER, EDGE, 11) + ''.join(C(x+20+18*i, y+18, 5, c) for i, c in enumerate((RED, GOLD, GREEN))) + L(x, y+34, x+w, y+34, FAINT, 1)
def cap(s): return T(W/2, H-8, s, 16, FG, w=600)
def scale(a, b, lo, hi): return lambda v: lo + (v-a)/(b-a)*(hi-lo)
def wrap(svg, desc):
    assert ' id=' not in svg
    role = 'group' if '<a ' in svg else 'img'
    return f'<svg class="hero-art" viewBox="0 0 {W} {H}" role="{role}" aria-label="{escape(desc)}">{svg}</svg>'

@lru_cache
def daily():
    """The daily table used on the pages: date index, `total` (NaN if any hour is missing) and the weather columns."""
    import sys; sys.path.insert(0, str(ROOT/'starter/src'))
    import os; old = os.getcwd(); os.chdir(ROOT/'starter')
    try:
        import bridge; h, w = bridge.load_hourly(), bridge.load_weather(); return h, w, bridge.daily_totals(h)
    finally: os.chdir(old)
