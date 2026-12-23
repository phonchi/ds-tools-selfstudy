"""Banner figures of the six labs and of four toolbox pages (serving, agent_extensions, multi_agent, verification)."""
import json, math, sys
from functools import lru_cache
from .kit import *

MID = ink(.72)
CHIP = PAPER

@lru_cache
def _outs(pg):
    sys.path.insert(0, str(ROOT/'tools'))
    from examples import blocks
    o = json.loads((ROOT/f'content/_out/{pg}.json').read_text())
    return [o[b['key']]['out'] for b in blocks((ROOT/f'content/{pg}.md').read_text())]
def stored(pg, n):
    """The stored output of the n-th executable block of a page (1-based)."""
    return _outs(pg)[n-1]
def starter():
    if str(ROOT/'starter') not in sys.path: sys.path.insert(0, str(ROOT/'starter'))
def B(x, y, s, size=28, fill=FG, anchor='middle', mono=False): return T(x, y, s, size, fill, anchor, mono, 700)
def chip(x, y, s, fg=FG, size=16, bg=CHIP, stroke='none', anchor='middle'):
    """Code in a dark pill; x is the centre (or the left/right edge with anchor start/end)."""
    w = len(str(s))*size*.61 + 18
    x0 = x - w/2 if anchor == 'middle' else x if anchor == 'start' else x - w
    return R(x0, y-size*.86, w, size*1.66, bg, stroke, 7, 1.6) + M(x0+w/2, y+size*.34, [(s, fg)], size, 'middle')
def M(x, y, parts, size=15, anchor='start', w=600):
    """Monospaced text made of (string, colour) parts, without ligatures."""
    if isinstance(parts, str): parts = [(parts, FG)]
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" font-weight="{w}" class="mono" style="font-variant-ligatures:none" xml:space="preserve">'
            + ''.join(f'<tspan fill="{c}">{escape(str(t))}</tspan>' for t, c in parts) + '</text>')
def tick(x, y, s=7, c=GREEN, w=3.2):
    return f'<path d="M{x-s:.1f} {y:.1f}l{s*.7:.1f} {s*.7:.1f}l{s*1.3:.1f} {-s*1.5:.1f}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def cross(x, y, s=6, c=RED, w=3.2):
    return f'<path d="M{x-s:.1f} {y-s:.1f}l{2*s:.1f} {2*s:.1f}M{x+s:.1f} {y-s:.1f}l{-2*s:.1f} {2*s:.1f}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>'

# ---------------------------------------------------------------- labs
@page('lab1')
def lab1():
    h, _, _ = daily()
    s = h[(h.timestamp.dt.year == 2019) & (h.timestamp.dt.hour == 8)]
    dow = s.timestamp.dt.day_of_week
    m = s.groupby(dow).total.mean()
    good, bad = s[~(dow >= 5)].total.mean(), s[~(dow > 5)].total.mean()
    out = stored('lab1', 3).split('Name')
    assert f'False    {good:.1f}' in out[0] and f'False    {bad:.1f}' in out[1] and (f'{good:.1f}', f'{bad:.1f}') == ('539.3', '461.8')
    bw, gap, x0, base = 46, 12, 22, 276
    Y = lambda v: base - v/600*206
    X = lambda i: x0 + i*(bw+gap)
    o = T(x0, 30, 'Mean crossings at 08:00, 2019', 15, DIM, 'start')
    o += L(x0-6, base, W-16, base, FAINT, 1.5)
    for i, d in enumerate('Mon Tue Wed Thu Fri Sat Sun'.split()):
        o += R(X(i), Y(m[i]), bw, base-Y(m[i]), BLUE if i < 5 else tint(BLUE, .3), BLUE, r=5)
        o += T(X(i)+bw/2, base+20, d, 15, DIM)
    assert (dow >= 5).equals(dow.isin([5, 6]))                                # the rule selects the weekend; the weekday mean is its complement
    o += key(L(X(0)-4, Y(good), X(4)+bw+4, Y(good), GREEN, 3.5) + L(X(4)+bw+4, Y(good), W-16, Y(good), GREEN, 1.5, '3 5')
             + B(W-16, Y(good)-10, f'{good:.1f}', 32, GREEN, 'end') + T(W-16, Y(good)+21, 'weekday mean', 15, GREEN, 'end', w=600) + chip(W-16, 34, 'weekend: >= 5', GREEN, 15, anchor='end'))
    o += key(chip(W-16, 170, 'weekend: > 5', GOLD, 15, stroke=GOLD, anchor='end'))   # the result of the changed rule is the student's prediction: not shown
    o += key(B(W-16-(12*15*.61+18)/2, 224, '?', 34, GOLD))
    return o + cap('Change one symbol. Is it still 539.3?'), (
        f'Bars of the mean 08:00 bicycle count for each day of the week in 2019 give a weekday mean of {good:.1f} when the weekend is day_of_week >= 5, and a question mark asks what the mean becomes when the weekend is > 5.')

@page('lab2')
def lab2():
    md = (ROOT/'content/lab2.md').read_text()
    vague = 'Make a plot of rain and cycling.'; assert f'*"{vague}"*' in md and f'\n{vague} Write the code' in md
    ref = md.split('```prompt\nGOAL', 1)[1].split('---solution---')[0].split('```')[0]
    sec, heads = [], []
    for ln in ('GOAL' + ref).strip().split('\n'):
        if ln.isupper(): heads.append(ln); sec.append([])
        elif ln.strip(): sec[-1].append(len(ln))
    assert heads == ['GOAL', 'CONTEXT', 'CONSTRAINTS', 'DONE WHEN'] and 'goal, context, constraints, done when' in md
    paper = CARD
    o = R(16, 22, 250, 46, paper, r=7) + f'<text x="141" y="51" font-size="15.5" font-weight="600" text-anchor="middle" fill="{INK}" font-style="italic">“{escape(vague)}”</text>'
    y = 86; body = ''
    for hd, lens in zip(heads, sec):
        body += M(30, y+15, [(hd, FG)], 15, w=700); y += 21
        for n in lens: body += R(30, y, 222*n/max(map(max, sec)), 4, BLUE, r=2, extra='opacity=".8"'); y += 6.5
        y += 4
    o += R(16, 80, 250, y-80+4, PANEL, MID, 8, 1.4) + body; yb = (80+y+2)/2
    ax, ay = 336, 165
    o += key(arrow((268, 45), (ax-30, ay-20), DIM, 2.4, bend=-14) + arrow((268, yb), (ax-42, ay+6), DIM, 2.4)
             + R(ax-42, ay-25, 84, 50, BLUE, r=25) + f'<text x="{ax}" y="{ay+6.5}" font-size="19" font-weight="700" text-anchor="middle" fill="{INK}">agent</text>')
    for yy, b in ((40, 12), (222, -12)):
        o += key(arrow((ax+28, ay + (-24 if yy < ay else 24)), (402, yy+36), GOLD, 2.4, bend=b)
                 + R(404, yy, 60, 72, tint(GOLD, .12), GOLD, 9, 2.2, 'stroke-dasharray="7 5"') + B(434, yy+48, '?', 34, GOLD))
    return o + cap('Same agent, two briefs. What changes?'), (
        'A one-sentence brief, Make a plot of rain and cycling, and a structured brief with the parts goal, context, constraints and done when both go to the same agent, '
        'and each of the two results is still a question mark.')

@page('lab3')
def lab3():
    import pandas as pd
    original, _, _ = daily()
    suspect = original.copy(); suspect.loc[10, 'total'] += 1
    suspect = pd.concat([suspect.drop(index=20), suspect.iloc[[30]]], ignore_index=True)
    n = len(suspect); assert n == len(original) == 124128 and f'rows: {n}' in stored('lab3', 1)
    dup = suspect.timestamp[suspect.timestamp.duplicated()]; lost = original.timestamp[~original.timestamp.isin(suspect.timestamp)]
    off = suspect[suspect.total != suspect.nb + suspect.sb].dropna()
    assert len(dup) == len(lost) == len(off) == 1
    dup, lost, off = dup.iloc[0], lost.iloc[0], off.iloc[0]
    assert str(dup) in stored('lab3', 4) and str(lost) in stored('lab3', 5) and f'{off.timestamp}  {off.total}  {off.nb}  {off.sb}' in stored('lab3', 5)
    assert (off.total, off.nb, off.sb) == (119, 72, 46)
    s = suspect.sort_values('timestamp', kind='stable').reset_index(drop=True)
    hr = pd.Timedelta(hours=1)
    show = [off.timestamp, None, lost - hr, lost + hr, None, dup, dup]              # the planted rows as they stand, without marks
    fmt = lambda t: f'{t.day} Oct {t:%H:%M}'
    cx = (26, 208, 252, 294); y = 22
    o = R(16, y, 288, 28, ink(.16), r=6) + M(cx[0], y+19, [('timestamp', DIM)]) + ''.join(M(x, y+19, [(c, DIM)], anchor='end') for x, c in zip(cx[1:], ('total', 'nb', 'sb')))
    y += 32; flags = []; seen = 0
    for r in show:
        if r is None:
            o += ''.join(C(40+14*i, y+7, 2.2, MID) for i in range(3)); y += 18; continue
        if isinstance(r, str):
            flags.append(R(16, y+1, 288, 26, 'none', GOLD, 6, 1.8, 'stroke-dasharray="6 4"') + M(cx[0], y+19, [(fmt(lost), GOLD)]) + T(318, y+19, 'this hour is gone', 15, GOLD, 'start', w=600)); y += 30; continue
        row = s[s.timestamp == r].iloc[0]
        o += R(16, y+1, 288, 26, PANEL, r=6) + M(cx[0], y+19, [(fmt(r), FG)]) + ''.join(M(x, y+19, [(f'{v:.0f}', FG)], anchor='end', w=500) for x, v in zip(cx[1:], (row.total, row.nb, row.sb)))
        y += 34
    o += key(B(392, 118, 3, 34, GOLD) + T(392, 146, 'planted defects', 15, FG, w=600) + T(392, 166, 'hide in these rows', 15, FG, w=600))
    o += key(B(20, 292, len(original), 26, FG, 'start') + T(122, 291, 'rows before. How many after?', 15, DIM, 'start') + B(352, 294, '?', 30, GOLD, 'start'))
    return o + cap('Three planted defects. Can you find them?'), (
        f'{['', 'One', 'Two', 'Three', 'Four', 'Five', 'Six'][len([r for r in show if r is not None])]} rows of a table of hourly counts in which three defects have been planted but not marked, with the question how many of the {len(original)} rows are left afterwards.')

@page('lab4')
def lab4():
    import numpy as np
    from scipy.stats import t
    x = np.random.default_rng(2027).normal(size=(18, 8))
    m = x.mean(1); half = t.ppf(.975, 7)*x.std(1, ddof=1)/np.sqrt(8); lo, hi = m-half, m+half
    assert f'interval {np.round([lo[0], hi[0]], 4)}' in stored('lab4', 2)          # row 1 is the page's own interval
    miss = [i for i in range(18) if lo[i] > 0 or hi[i] < 0]; assert [i+1 for i in miss] == [7, 8, 17]
    assert 'central quantile range [0. 3.]' in stored('lab4', 1)
    X = scale(-1.9, 1.9, 20, 316); Y = lambda i: 44 + i*15.1; k, nv = x.shape
    # how many miss is the opening prediction of the page: every interval looks the same and the true mean is not drawn
    o = ''.join(L(X(lo[i]), Y(i), X(hi[i]), Y(i), BLUE, 5) + C(X(lo[i]), Y(i), 2.5, BLUE) + C(X(hi[i]), Y(i), 2.5, BLUE) + C(X(m[i]), Y(i), 4.6, FG) for i in range(k))
    o += T(168, 28, f'{k} intervals, simulated', 15, DIM)
    o += key(B(394, 112, 'How many', 28, GOLD) + B(394, 146, 'miss?', 28, GOLD))
    o += key(T(394, 206, 'the true mean', 15, FG, w=600) + T(394, 226, 'is hidden', 15, FG, w=600))
    o += key(T(394, 272, f'{2*.975-1:.0%} intervals', 15, DIM) + T(394, 292, f'from {nv} values each', 15, DIM))
    return o + cap(f'How many of these {2*.975-1:.0%} intervals miss?'), (
        f'{k} simulated {2*.975-1:.0%} confidence intervals drawn as horizontal bars, all in the same colour and without the true mean, with the question how many of them miss it.')

@page('lab5')
def lab5():
    starter()
    from labs.lab5_noise import make_data
    from sklearn.feature_selection import SelectKBest, f_classif
    X, y = make_data(2031); n, p = X.shape
    a = set(SelectKBest(f_classif, k=20).fit(X, y).get_support(indices=True)); b = set(SelectKBest(f_classif, k=20).fit(X[1:], y[1:]).get_support(indices=True))
    assert f'columns in both lists: {len(a & b)} of 20' in stored('lab5', 4) and (n, p, len(a), len(b)) == (50, 5000, 20, 20)
    # how many columns the two lists share is an exercise of the page: the second row stays open
    step = (W-48)/(len(a)-1); bw, y1, y2, bh = 14, 44, 178, 58
    o = T(20, 30, f'Simulated noise: the best {len(a)} of {p} columns', 15, DIM, 'start')
    o += ''.join(R(24+i*step-bw/2, y1, bw, bh, BLUE, r=4) for i in range(len(a)))
    o += key(''.join(L(24+i*step, y1+bh+4, 24+i*step, y2-4, MID, 1.6, '2 5') for i in range(len(a))))
    o += key(''.join(R(24+i*step-bw/2, y2, bw, bh, tint(GOLD, .10), GOLD, 4, 1.8, 'stroke-dasharray="4 3"') for i in range(len(b)))
             + T(20, y2+bh+22, f'Remove one of the {n} people and choose {len(b)} again', 15, DIM, 'start'))
    o += key(B(W/2, 306, '? of 20 stay', 30, GOLD))
    return o + cap('Remove one person. Which columns survive?'), (
        f'Twenty marks for the columns selected from {p} columns of simulated noise with all {n} people, and twenty empty marks for the selection after one person is removed, '
        'with the question how many columns stay.')

@page('lab6')
def lab6():
    xs = [3, 1, 2]
    assert '#eval badSort [3, 1, 2]' in (ROOT/'content/lab6.md').read_text() and "'badSortOrdered' does not depend on any axioms" in stored('lab6', 7)
    # what badSort returns and whether the proof is accepted are predictions of the page: nothing is decided here
    o = ''.join(R(20+62*i, 30, 54, 60, BLUE, r=8) + f'<text x="{47+62*i}" y="71" font-size="32" font-weight="700" text-anchor="middle" fill="{INK}" class="mono">{v}</text>' for i, v in enumerate(xs))
    o += arrow((206, 60), (236, 60), DIM, 2.4) + chip(288, 60, 'badSort', FG, 17, stroke=MID) + arrow((340, 60), (370, 60), DIM, 2.4)
    o += key(R(376, 30, 84, 60, tint(GOLD, .10), GOLD, 8, 2.4, 'stroke-dasharray="7 5"') + B(418, 72, '?', 34, GOLD))
    def row(y, name, val, c, mark, dash=''):
        return (R(20, y, 440, 68, PANEL, c, 10, 2, dash) + C(58, y+34, 19, 'none', c, 2.6, dash) + mark(58, y+34) + B(94, y+42, name, 24, FG, 'start')
                + (M(440, y+43, [(val, c)], 24, 'end', 700) if len(val) > 1 else B(424, y+46, val, 34, c)))
    o += key(row(128, 'Ordered', '?', GOLD, lambda x, y: '', 'stroke-dasharray="7 5"'))
    o += key(row(214, 'Same elements', '?', GOLD, lambda x, y: '', 'stroke-dasharray="7 5"'))
    return o + cap('What does this specification guarantee?'), (
        'The list 3, 1, 2 goes into badSort and the output is a question mark, as are the two properties Ordered and Same elements of that output.')

# ---------------------------------------------------------------- toolbox
@page('serving')
def serving():
    import numpy as np
    from pydantic import BaseModel, ConfigDict, Field, ValidationError
    from sklearn.linear_model import Ridge
    class Request(BaseModel):
        model_config = ConfigDict(extra='forbid', strict=True)
        hour: int = Field(ge=0, le=23)
        lag: int = Field(ge=0)
    h, _, _ = daily()
    d = h[h.timestamp.dt.year.eq(2019)].copy(); d['lag'] = d.total.shift(24); d['hour'] = d.timestamp.dt.hour; d = d.dropna()
    feats = lambda hour, lag: np.column_stack([np.sin(np.asarray(hour)*2*np.pi/24), np.cos(np.asarray(hour)*2*np.pi/24), lag])
    model = Ridge(alpha=1).fit(feats(d.hour, d.lag), d.total)
    why = {'less_than_equal': '{} above {le}', 'greater_than_equal': '{} below {ge}', 'int_type': '{} is text', 'missing': '{} is missing'}
    lanes = []
    for pl in [{"hour": 8, "lag": 200}, {"hour": 24, "lag": 20}, {"hour": 8, "lag": -2}, {"hour": "8", "lag": 20}, {"hour": 8}]:
        try: r = Request.model_validate(pl); lanes.append((pl, 200, None, float(np.maximum(0, model.predict(feats([r.hour], [r.lag])))[0])))
        except ValidationError as e: lanes.append((pl, 422, e.errors()[0], None))
    assert all(f'{pl} 422' in stored('serving', 5) for pl, code, *_ in lanes[1:]) and [l[1] for l in lanes] == [200] + [422]*4
    assert stored('serving', 4).startswith(f"200 {{'prediction': {lanes[0][3]:.2f}") and f'{lanes[0][3]:.2f}' == '186.77'
    wx, o = 252, ''
    o += R(wx-5, 68, 10, 226, FG, r=5, extra='opacity=".85"')
    o += T(wx, 314, 'the request schema', 15, DIM)
    for i, (pl, code, err, pred) in enumerate(lanes):
        y = 41 + 52*i; js = json.dumps(pl, separators=(',', ':')); parts = [(js, FG)]
        card = R(16, y-19, 208, 38, PAPER, MID if code == 422 else GREEN, 8, 1.6) + M(26, y+5.5, parts)
        if code == 422:                                         # which of these pass is asked on the page: the status stays open
            o += card + arrow((226, y), (wx-8, y), DIM, 2.4) + key(B(292, y+12, '?', 34, GOLD), 2)
        else:
            o += card + key(arrow((226, y), (270, y), GREEN, 2.6) + tick(280, y+1, 6.5) + B(296, y+8, code, 24, GREEN, 'start')
                            + T(350, y+5.5, f'predicts {pred:.2f}', 15, FG, 'start', w=600))
    o += key(T(326, 152, 'pass with 200', 15, DIM, 'start') + T(326, 173, 'or stop with 422', 15, DIM, 'start'), 3)
    return o + cap('Five requests reach the boundary. Which pass?'), (
        f'Five requests arrive at the request schema of the service: one valid request passes with status 200 and the prediction {lanes[0][3]:.2f}, '
        'and four others (an hour of 24, a negative lag, an hour sent as text, a missing lag) carry a question mark.')

@page('agent_extensions')
def agent_extensions():
    import pandas as pd
    d = pd.read_csv(RAW/'fremont_hourly.csv')
    def inspect_day(date):
        rows = d[d.timestamp.str.startswith(date)]
        return {"rows": len(rows), "missing": int(rows.total.isna().sum()), "zero": int(rows.total.eq(0).sum())}
    day = '2026-11-13'; res = inspect_day(day)
    assert str(res) == stored('agent_extensions', 1).strip() and res == {'rows': 24, 'missing': 0, 'zero': 24}
    o = R(16, 22, 104, 48, BLUE, r=24) + f'<text x="68" y="52" font-size="19" font-weight="700" text-anchor="middle" fill="{INK}">agent</text>'
    for i, (name, on) in enumerate((('tool', 1), ('resource', 0), ('prompt', 0))):
        x = 196 + 92*i; wd = 86
        o += R(x, 26, wd, 40, tint(GOLD, .16) if on else PANEL, GOLD if on else MID, 8, 2.2 if on else 1.4, '' if on else 'stroke-dasharray="4 4"') + T(x+wd/2, 51.5, name, 16, GOLD if on else DIM, w=700 if on else 500)
    o += L(120, 46, 196, 46, MID, 2)
    call = f'inspect_day("{day}")'
    o += key(arrow((239, 68), (239, 96), GOLD, 2.4) + chip(W-16, 116, call, FG, 17, stroke=GOLD, anchor='end'))
    tiles = ''
    for i, (k, v) in enumerate(res.items()):
        x = 148 + 108*i; hot = k == 'zero'
        tiles += R(x, 158, 100, 74, tint(GOLD, .16) if hot else PANEL, GOLD if hot else 'none', 10, 2.2) + T(x+50, 181, k, 15, GOLD if hot else DIM, w=600) + B(x+50, 220, v, 34, GOLD if hot else FG)
    o += key(arrow((300, 132), (300, 154), DIM, 2.4) + tiles)
    o += key(arrow((144, 195), (68, 74), DIM, 2.4, bend=-34))
    rows = d[d.timestamp.str.startswith(day)].total.tolist(); assert len(rows) == 24 and all(v == 0 for v in rows)
    cw = (W-40)/24
    o += key(''.join(R(20+cw*i+1.5, 262, cw-3, 22, 'none' if v == 0 else BLUE, GOLD if v == 0 else 'none', 4, 1.8) for i, v in enumerate(rows))
             + T(W/2, 308, f'{len(rows)} hours recorded on {pd.Timestamp(day):%-d %B %Y}, every one 0', 15, DIM))
    return o + cap('Nothing is missing, yet every hour reads zero'), (
        f'An agent connected to a tool, a resource and a prompt calls the tool {call} and gets rows {res["rows"]}, missing {res["missing"]}, zero {res["zero"]}: '
        'no hour is missing, yet every recorded count is zero.')

@page('multi_agent')
def multi_agent():
    P, Rv = 40, 20; ns = (1, 2, 4, 8)
    tot = {n: P/n + Rv for n in ns}; sp = {n: (P+Rv)/tot[n] for n in ns}
    assert all(f'{n} {tot[n]} {round(sp[n], 2)}' in stored('multi_agent', 4) for n in ns)
    x0, k, bh = 66, 5.5, 54
    o = T(16, 30, 'agents', 15, DIM, 'start') + T(x0+P*k/2, 30, f'{P} min of divisible work', 15, DIM)
    rev = tots = ''; widths = {}
    for r, n in enumerate(ns):
        y = 42 + 66*r; lh = bh/n; wd = P/n*k; widths[n] = wd
        o += B(40, y+36, n, 26) + ''.join(R(x0, y+i*lh, wd, lh, BLUE, CARD, min(4, lh/2), 1.2) for i in range(n))
        rev += R(x0+wd, y, Rv*k, bh, GOLD, CARD, 6, 1.8) + ''.join(L(x0+wd+12+14*i, y+bh-7, x0+wd+26+14*i, y+7, ink(.28), 2) for i in range(0))
        if r == 0: rev += f'<text x="{x0+wd+Rv*k/2:.1f}" y="{y+33}" font-size="16" font-weight="700" text-anchor="middle" fill="{INK}">review {Rv}</text>'
        tots += T(x0+tot[n]*k+10, y+33, f'{tot[n]:.0f} min', 16, FG, 'start', w=600)
    o += key(rev) + key(tots)
    assert all(abs(widths[n]/widths[1] - (P/n)/P) < 1e-12 for n in ns) and abs(Rv*k/widths[1] - Rv/P) < 1e-12   # widths are proportional to minutes
    y = 42 + 66*3
    o += key(B(W-16, y+44, f'{sp[8]:.1f}×', 34, GOLD, 'end') + T(W-16, y+10, 'speed-up', 15, GOLD, 'end', w=600))
    return o + cap('Eight agents, yet only 2.4 times faster'), (
        f'With 1, 2, 4 and 8 agents the {P} minutes of divisible work take ' + ', '.join(f'{P/n:.0f}' for n in ns) + f' minutes but the {Rv}-minute human review never shrinks, '
        'so the totals are ' + ', '.join(f'{tot[n]:.0f}' for n in ns) + f' minutes and eight agents are only {sp[8]:.1f} times faster.')

@page('verification')
def verification():
    assert 'x = 0, y = -1' in stored('verification', 3) and stored('verification', 3).startswith('sat') and stored('verification', 4).strip() == 'unsat'
    cex = (0, -1); pre = lambda x, y: x >= 0; post = lambda x, y: x + y >= 0
    assert pre(*cex) and not post(*cex)
    assert all(post(x, y) for x in range(0, 50) for y in range(0, 50))            # with y >= 0 no counterexample is left
    s = 38; X = lambda v: 152 + v*s; Y = lambda v: 160 - v*s; e = 3.55
    o = path([(X(-e), Y(e)), (X(e), Y(e)), (X(e), Y(-e))], 'none', 0, tint(GREEN, .20), close=True)
    o += L(X(-e), Y(e), X(e), Y(-e), GREEN, 2.4) + L(X(-e), Y(0), X(e), Y(0), FAINT, 1.2) + L(X(0), Y(-e), X(0), Y(e), FAINT, 1.2)
    o += T(X(3)+10, Y(2.5)+5.5, 'x + y ≥ 0', 16, GREEN, 'end', w=700)
    bad = ''
    for x in range(-3, 4):
        for y in range(-3, 4):
            if not pre(x, y): o += C(X(x), Y(y), 3, MID)
            elif post(x, y): o += C(X(x), Y(y), 7, BLUE, BLUE)
            elif (x, y) != cex: bad += C(X(x), Y(y), 6.5, GROUND, RED, 2.4)
    o += key(bad)
    o += chip(388, 44, 'x >= 0', FG, 17) + arrow((388, 62), (388, 80), DIM, 2) + chip(388, 100, 'x = x + y', FG, 17) + arrow((388, 118), (388, 136), DIM, 2) + chip(388, 156, 'x >= 0 ?', FG, 17, stroke=MID)
    o += key(C(X(cex[0]), Y(cex[1]), 15, 'none', GOLD, 2.6) + C(X(cex[0]), Y(cex[1]), 7, GOLD, INK, 1.8)
             + T(388, 214, 'Z3 finds', 15, DIM) + B(388, 250, f'({cex[0]}, −{-cex[1]})', 32, GOLD))
    o += key(T(388, 292, 'add y ≥ 0: none left', 15, GREEN, w=600))
    return o + cap('One missing assumption admits a counterexample'), (
        'On an integer lattice with the half-plane x + y >= 0 shaded, the point (0, -1) found by Z3 has x >= 0 but lies outside, so x + y can be negative unless y >= 0 is also assumed.')