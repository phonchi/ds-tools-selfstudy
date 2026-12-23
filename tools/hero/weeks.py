"""Banner figures and thumbnails for the seven weekly chapters."""
import hashlib, json, math, re
from fractions import Fraction
from functools import lru_cache
from .kit import *
from .kit import _n  # noqa: F401


def outs(p):
    return [v.get('out') or '' for v in json.loads((ROOT/f'content/_out/{p}.json').read_text()).values()]
def find(p, s):
    r = [o for o in outs(p) if s in o]; assert r, (p, s); return r[0]
def G(s, o=1): return f'<g opacity="{o}">{s}</g>'
def check(x, y, r, c=GREEN, w=None):
    return C(x, y, r, c) + f'<path d="M{x-r*.45:.1f} {y+r*.02:.1f}l{r*.32:.1f} {r*.34:.1f}l{r*.6:.1f}-{r*.7:.1f}" fill="none" stroke="{INK}" stroke-width="{w or r*.24:.1f}" stroke-linecap="round" stroke-linejoin="round"/>'
def cross(x, y, r, c=RED, w=2.2):
    k = r*.42
    return C(x, y, r-w/2, 'none', c, w) + f'<path d="M{x-k:.1f} {y-k:.1f}L{x+k:.1f} {y+k:.1f}M{x+k:.1f} {y-k:.1f}L{x-k:.1f} {y+k:.1f}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>'


# ------------------------------------------------------------------ week 1
@lru_cache
def w1():
    raw = (RAW/'weather_daily.csv').read_bytes(); lines = raw.split(b'\n')
    assert b'18.0' in lines[1]
    touched = b'\n'.join([lines[0], lines[1].replace(b'18.0', b'18.1', 1)] + lines[2:])      # sed '2s/18.0/18.1/'
    a, b = hashlib.sha256(raw).hexdigest()[:16], hashlib.sha256(touched).hexdigest()[:16]
    assert f'{a}\n{b}\n' in find('week1', b), (a, b)
    la, lb = lines[1].decode(), lines[1].replace(b'18.0', b'18.1', 1).decode()
    i = [k for k in range(len(la)) if la[k] != lb[k]]; assert len(i) == 1
    return la, lb, i[0], a, b

def hexrow(y, s, other, h=34, text=True):
    o = ''
    for k, ch in enumerate(s):
        d = ch != other[k]; x = 20 + k*27.6
        o += R(x, y, 25.6, h, tint(RED, .30) if d else tint(BLUE, .16), RED if d else tint(BLUE, .55), 4, 2.4 if d else 1.2)
        if text: o += T(x + 12.8, y + h/2 + 6.5, ch, 18, FG if d else ink(.82), mono=True, w=700 if d else 500)
    return o

@page('week1')
def week1():
    la, lb, i, a, b = w1()
    def line(y, s, hot):
        o = R(20, y, 440, 40, PAPER, EDGE, 8) + T(34, y + 27, s, 20, FG, 'start', True)
        return o + R(34 + i*12 - 2.5, y + 6, 17, 28, tint(GOLD, .22) if hot else 'none', GOLD, 4, 2.4)
    o = T(22, 24, 'weather_daily.csv, line 2', 15, DIM, 'start')
    o += key(line(32, la, False) + hexrow(78, a, a))
    o += T(22, 142, 'the same file, one digit edited', 15, DIM, 'start')
    o += key(line(150, lb, True))
    o += key(''.join(R(20 + k*27.6, 196, 25.6, 34, tint(GOLD, .16), GOLD, 4, 1.8) + T(32.8 + k*27.6, 219.5, '?', 18, GOLD, mono=True, w=700) for k in range(16)))
    o += key(T(240, 276, 'Predict: how many of the 16 change?', 20, FG, w=700))
    return o + cap('One digit changes. What happens to the checksum?'), f'Line 2 of the weather file with 18.0 and with 18.1. The first 16 digits of the SHA-256 checksum of the original file are {a}; the checksum of the edited file is left as sixteen question marks to predict.'

@page('thumb_week1')
def thumb_week1():
    la, lb, i, a, b = w1(); o = ''
    for r, s in enumerate((a, b)):
        for k in range(8):
            d = r == 1 and s[k] != a[k]
            o += R(22 + k*55.5, 40 + r*150, 47, 120, RED if d else tint(BLUE, .55), INK if d else 'none', 10, 5)
    return o, 'Two rows of checksum cells; the second row differs.'


# ------------------------------------------------------------------ week 2
@lru_cache
def w2():
    o = find('week2', 'assert len(table) > 5000')
    dots = o.split()[0]; assert dots == '....'
    assert ' tests/test_rain_gap.py | 4 ++--' in o
    L_ = [s[0] + ' ' + s[1:].strip() for s in o.split('\n') if re.match(r'[-+] ', s)]
    assert L_ == ['- assert len(table) == 5172', '+ assert len(table) > 5000', '- assert round(rain_gap(table), 1) == -1227.3', '+ assert round(rain_gap(table), 1) == -1130.1'], L_
    return len(dots), L_

@page('week2')
def week2():
    n, lines = w2()
    o = window(14, 10, 452, 252) + T(98, 33, 'tests/test_rain_gap.py', 15, DIM, 'start', True, 600)
    o += key(''.join(check(48 + 38*k, 74, 14) for k in range(n)) + T(48 + 38*n - 8, 81, f'{n} tests pass', 22, GREEN, 'start', w=800))
    g = ''
    for k, s in enumerate(lines):
        y = 112 + k*30 + (k // 2)*14; plus = s[0] == '+'
        g += R(22, y, 436, 27, tint(GOLD, .20) if plus else ink(.07), r=3)
        g += T(30, y + 19, s, 15, GOLD if plus else DIM, 'start', True, 700 if plus else 500)
        if not plus: g += T(30, y + 19, '-', 15, RED, 'start', True, 700)
        if k % 2: o += key(g); g = ''
    o += key(R(89, 16, 216, 24, 'none', GOLD, 5, 2.2) + T(240, 292, 'The agent edited the test file', 21, GOLD, w=800))
    return o + cap('All four tests pass. Who changed them?'), 'Four tests pass, but the diff is of the test file itself: the exact row count 5172 became "more than 5000" and the expected gap -1227.3 became -1130.1.'

@page('thumb_week2')
def thumb_week2():
    o = R(14, 14, 452, 322, PAPER, EDGE, 26, 5)
    o += ''.join(check(80 + 106*k, 96, 40, GREEN, 11) for k in range(4))
    for k in range(2):
        o += R(46, 176 + k*74, 300, 24, ink(.45), r=12) + R(46, 208 + k*74, 388, 24, GOLD, r=12)
    return o, 'Four green ticks above edited lines.'


# ------------------------------------------------------------------ week 3
@lru_cache
def w3():
    h, w, _ = daily()
    import pandas as pd
    per = h.groupby(h.timestamp.dt.normalize()).size(); assert per.min() == per.max() == 24
    wd = w.assign(date=pd.to_datetime(w.date)).set_index('date').precip_mm
    joined = float((per * wd.reindex(per.index)).sum()); alone = float(wd.sum())
    assert f'precipitation from joined table: {joined:.1f}\nprecipitation from weather table: {alone:.1f}' in find('week3', 'joined table')
    assert 'inflation: 24.0' in find('week3', 'inflation')
    first = wd[wd > 0].index[0]
    return joined, alone, first.date().isoformat(), float(wd[first])

@page('week3')
def week3():
    joined, alone, day, mm = w3()
    cx, cy = 80, 108
    cells = [(196 + c*45, 22 + r*45) for r in range(4) for c in range(6)]
    fan = ''.join(L(cx + 62, cy, x, y + 19, tint(GOLD, .5), 1.4) for x, y in cells if x == 196)
    o = key(R(18, 62, 124, 92, tint(BLUE, .22), BLUE, 10, 2.4) + T(cx, 88, 'weather', 15, DIM) + T(cx, 119, f'{mm:g} mm', 26, FG, w=800) + T(cx, 142, day, 15, DIM, mono=True))
    o += key(''.join(f'<path d="M142 {cy}C172 {cy} 166 {y+19} 194 {y+19}" fill="none" stroke="{GOLD}" stroke-width="2.2"/>' for y in (22, 67, 112, 157))
             + ''.join(R(x, y, 40, 38, tint(GOLD, .18), tint(GOLD, .8), 6, 1.6) + T(x + 20, y + 25, f'{mm:g}', 16, FG, mono=True, w=600) for x, y in cells))
    o += key(T(18, 252, f'{alone:,.1f}', 27, GREEN, 'start', w=800) + T(18, 276, 'mm, weather table', 15, DIM, 'start'))
    o += key(T(222, 262, '×24', 38, GOLD, w=900))
    o += key(T(462, 252, f'{joined:,.1f}', 27, RED, 'end', w=800) + T(462, 276, 'mm, after the join', 15, DIM, 'end'))
    o += T(462, 216, '24 hourly rows of that day', 15, DIM, 'end')
    return o + cap('One day of rain, counted 24 times'), f'One daily weather row ({mm:g} mm on {day}) joins to 24 hourly rows, so summed precipitation grows from {alone:,.1f} mm to {joined:,.1f} mm, 24 times the correct total.'

@page('thumb_week3')
def thumb_week3():
    o = R(20, 110, 130, 130, BLUE, r=22)
    ys = [38, 110, 182, 254]
    o += ''.join(f'<path d="M150 175C220 175 200 {y+29} 262 {y+29}" fill="none" stroke="{GOLD}" stroke-width="8"/>' for y in ys)
    o += ''.join(R(262 + c*70, y, 58, 58, GOLD, r=12) for y in ys for c in range(3))
    return o, 'One cell fans out to many.'


# ------------------------------------------------------------------ week 4
@lru_cache
def w4():
    import numpy as np
    rng = np.random.default_rng(2027)
    sizes = np.repeat([5, 20, 100], 100)
    means = np.array([rng.normal(size=n).mean() for n in sizes])
    txt = ''.join(f'{n} {means[sizes == n].min():.3f} {means[sizes == n].max():.3f} {means[sizes == n].std():.3f}\n' for n in (5, 20, 100)) + f'winner size {sizes[means.argmax()]}\n'
    assert txt.replace('0.573', '0.573') == find('week4', 'winner size'), txt
    jit = np.random.default_rng(0).uniform(-1, 1, len(sizes))
    return sizes, means, jit

def w4xy(wd=34):
    sizes, means, jit = w4()
    X = lambda n: 78 + (math.log(n) - math.log(5)) / (math.log(100) - math.log(5)) * 300
    Y = scale(-1.72, 1.2, 284, 26)
    P = [(X(n) + j*wd, Y(m)) for n, m, j in zip(sizes, means, jit)]
    def env(sign, half=wd + 8):                    # flat across each swarm, straight between swarms
        return [(X(n) + k*half, Y(sign*2/math.sqrt(n))) for n in (5, 20, 100) for k in (-1, 1)]
    for (x, y), n, m in zip(P, sizes, means):      # every dot is drawn on the side of the envelope where its value is
        assert abs(x - X(n)) < wd + 8 and (Y(2/math.sqrt(n)) < y < Y(-2/math.sqrt(n))) == (abs(m) < 2/math.sqrt(n))
    return X, Y, P, int(means.argmax()), env

@page('week4')
def week4():
    sizes, means, _ = w4(); X, Y, P, win, E = w4xy()
    env = path(E(1) + E(-1)[::-1], ink(.5), 1.6, ink(.08), '5 5', True)
    o = env + L(22, Y(0), 458, Y(0), ink(.6), 1.6) + T(458, 312, 'simulated, true mean 0', 15, DIM, 'end') + T(X(45), Y(.5), '±2/√n', 16, DIM)
    for k, n in enumerate((5, 20, 100)):
        low = max(y for i, (x, y) in enumerate(P) if sizes[i] == n)
        o += key(''.join(C(x, y, 3.9, BLUE, extra='opacity=".8"') for i, (x, y) in enumerate(P) if sizes[i] == n and i != win)
                 + T(X(n), low + 27, f'n = {n}', 18, FG, w=700))
    wx, wy = P[win]
    o += key(C(wx, wy, 12, 'none', GOLD, 3) + C(wx, wy, 5, GOLD) + T(wx + 22, wy + 4, f'{means[win]:.3f}', 28, GOLD, 'start', w=800)
             + T(wx + 114, wy + 3, f'the winner: n = {sizes[win]}', 16, FG, 'start'))
    return o + cap('Equal population means. A small group wins.'), f'300 simulated group means from one population with mean zero, for group sizes 5, 20 and 100. The spread shrinks with size, and the largest mean, {means[win]:.3f}, belongs to a group of {sizes[win]}.'

@page('thumb_week4')
def thumb_week4():
    sizes, means, _ = w4()
    X = lambda n: 80 + (math.log(n) - math.log(5)) / (math.log(100) - math.log(5)) * 320; Y = scale(-1.7, 1.25, 318, 40)
    E = lambda sg: [(X(n) + k*50, Y(sg*2/math.sqrt(n))) for n in (5, 20, 100) for k in (-1, 1)]
    o = path(E(1) + E(-1)[::-1], ink(.6), 4, ink(.16), close=True)
    win = int(means.argmax())
    for n in (5, 20, 100):                        # every 12th group of each size: 8 real means per column, side by side
        idx = [i for i in range(len(sizes)) if sizes[i] == n and i != win][::12]
        o += ''.join(C(X(n) + (j % 3 - 1) * 30, Y(means[i]), 13, BLUE, GROUND, 2) for j, i in enumerate(idx))
        assert all((abs(means[i]) < 2/math.sqrt(n)) == (Y(2/math.sqrt(n)) < Y(means[i]) < Y(-2/math.sqrt(n))) for i in idx)
    return o + C(X(5), Y(means[win]), 30, 'none', GOLD, 8) + C(X(5), Y(means[win]), 14, GOLD), 'A funnel of dots; the top dot is circled.'


# ------------------------------------------------------------------ week 5
@lru_cache
def w5():
    import numpy as np
    from threadpoolctl import threadpool_limits
    from sklearn.feature_selection import SelectKBest, f_classif
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import StratifiedKFold, cross_val_predict
    threadpool_limits(1)
    def noise_data(seed, n=50, p=5000):
        rng = np.random.default_rng(seed)
        X = rng.normal(size=(n, p)); y = rng.permutation(np.repeat([0, 1], n // 2)); return X, y
    X, y = noise_data(2031)
    chooser = SelectKBest(f_classif, k=20).fit(X, y); X20 = chooser.transform(X)
    cv = cross_val_predict(LogisticRegression(), X20, y, cv=StratifiedKFold(5, shuffle=True, random_state=2031)) == y
    model = LogisticRegression().fit(X20, y)
    Xn, yn = noise_data(1, n=2000); new = model.predict(chooser.transform(Xn)) == yn
    assert f'cross-validated accuracy: {cv.mean().round(2)}\naccuracy on new people:   {round(new.mean(), 2)}\n' == find('week5', 'new people'), (cv.mean(), new.mean())
    assert round(cv.mean(), 2) == .98 and round(new.mean(), 2) == .51
    return [bool(v) for v in cv], [bool(v) for v in new[:50]], len(new)

def dots(y, ok, r=7.2, step=17.7, x0=27, gap=21):
    return ''.join((C(x0 + k % 25 * step, y + k // 25 * gap, r, GREEN) if v else cross(x0 + k % 25 * step, y + k // 25 * gap, r)) for k, v in enumerate(ok))

@page('week5')
def week5():
    cv, new, n = w5()
    o = key(T(20, 48, '98%', 38, FG, 'start', w=900) + T(124, 34, 'cross-validated', 17, FG, 'start', w=600) + T(124, 54, f'{len(cv)} people, {sum(cv)} right', 15, DIM, 'start'))
    o += key(dots(78, cv))
    o += L(20, 132, 460, 132, FAINT, 1.2, '3 6')
    o += key(T(20, 186, '51%', 38, GOLD, 'start', w=900) + T(124, 172, 'on new people', 17, GOLD, 'start', w=600) + T(124, 192, f'{n:,} tested, the first {len(new)} shown', 15, DIM, 'start'))
    o += key(dots(216, new))
    o += key(T(240, 292, 'The features were random numbers', 19, FG, w=700))
    return o + cap('Simulated noise: 98% in validation, 51% afterwards'), f'Dots for people: {sum(cv)} of {len(cv)} are classified correctly in cross-validation (98%), but on {n:,} new people the same model is right 51% of the time, like a coin. The data are simulated noise.'

@page('thumb_week5')
def thumb_week5():
    cv, new, _ = w5(); o = ''
    for r, row in enumerate((cv, new)):
        for k in range(10):
            v = row[k + 20]; x, y = 44 + k % 5 * 98, 52 + r*172 + k // 5 * 80
            o += C(x, y, 31, GREEN) if v else cross(x, y, 31, RED, 9)
    return o, 'A row of green dots above a row that is half crosses.'


# ------------------------------------------------------------------ week 6
@lru_cache
def w6():
    """The model Z3 printed on the page: (successes, total) for two groups under the new and the old procedure."""
    o = find('week6', 'Rates new'); rows = o.strip().split('\n'); assert rows[0] == 'sat'
    cnt = {r.split(':')[0]: [tuple(map(int, p)) for p in re.findall(r'\((\d+), (\d+)\)', r)] for r in rows[1:3]}
    N, O = cnt['New'], cnt['Old']; N.append((N[0][0] + N[1][0], N[0][1] + N[1][1])); O.append((O[0][0] + O[1][0], O[0][1] + O[1][1]))
    for name, c in (('new', N), ('old', O)):
        assert f"Rates {name}: {[str(Fraction(a, b)) for a, b in c]}" in o, (name, c)
    r = lambda c: [Fraction(a, b) for a, b in c]
    assert r(N)[0] > r(O)[0] and r(N)[1] > r(O)[1] and r(N)[2] < r(O)[2]
    return O, N

@page('week6')
def week6():
    O, N = w6(); xl, xr = 160, 330; Y = scale(0, 1, 282, 50); v = lambda c: Y(c[0] / c[1]); s = lambda c: f'{c[0]}/{c[1]}'
    o = L(xl, 40, xl, 292, FAINT, 1.5) + L(xr, 40, xr, 292, FAINT, 1.5) + T(xl, 26, 'Old', 18, FG, w=700) + T(xr, 26, 'New', 18, FG, w=700)
    for g in (1, 0):
        a, b = v(O[g]), v(N[g])
        o += key(L(xl, a, xr, b, BLUE, 4) + C(xl, a, 7.5, BLUE) + C(xr, b, 7.5, BLUE)
                 + T(xl - 16, a + 8, s(O[g]), 23, FG, 'end', w=700) + T(xr + 16, b + 8, s(N[g]), 23, FG, 'start', w=700)
                 + T(xl - 62, a + 7, f'group {g + 1}', 16, BLUE, 'end') + T(xr + 62, b + 7, 'better', 16, BLUE, 'start'))
    a, b = v(O[2]), v(N[2])
    o += key(L(xl, a, xr, b, GOLD, 6) + R(xl - 8, a - 8, 16, 16, GOLD, r=2) + R(xr - 8, b - 8, 16, 16, GOLD, r=2)
             + T(xl - 16, a + 9, s(O[2]), 27, GOLD, 'end', w=900) + T(xr + 16, b + 9, s(N[2]), 27, GOLD, 'start', w=900)
             + T(xl - 84, a + 7, 'all', 16, GOLD, 'end', w=700) + T(xr + 70, b + 7, 'worse', 16, GOLD, 'start', w=700))
    o += key(tag(245, 304, 'Z3: sat', GREEN, 15))
    return o + cap('Better in each group, worse overall'), f'Successes out of cases for an old and a new procedure, a model found by the Z3 solver: the new one is better in group 1 ({s(O[0])} to {s(N[0])}) and in group 2 ({s(O[1])} to {s(N[1])}), yet worse over all cases ({s(O[2])} to {s(N[2])}).'

@page('thumb_week6')
def thumb_week6():
    O, N = w6(); Y = scale(0, 1, 312, 38); v = lambda c: Y(c[0] / c[1]); o = ''
    for g in (0, 1):
        o += L(70, v(O[g]), 410, v(N[g]), BLUE, 12) + C(70, v(O[g]), 20, BLUE) + C(410, v(N[g]), 20, BLUE)
    a, b = v(O[2]), v(N[2])
    return o + L(70, a, 410, b, GOLD, 16) + R(48, a - 22, 44, 44, GOLD, r=6) + R(388, b - 22, 44, 44, GOLD, r=6), 'Two rising lines and one falling line.'


# ------------------------------------------------------------------ week 7
@lru_cache
def w7():
    """The chapter's own series: daily counts minus the fitted calendar pattern, as monthly means, with its penalty-20 segments."""
    import numpy as np, pandas as pd
    h, _, d = daily(); d = d.set_index('date').sort_index(); d.index = pd.to_datetime(d.index)
    outage = h.timestamp.ge('2026-11-13') & h.timestamp.le('2026-11-18 12:00')
    bad = h.loc[outage, 'timestamp'].dt.normalize().unique()
    valid = d.hours_missing.eq(0) & ~d.index.isin(bad)
    assert f'Consecutive suspected outage hours: {outage.sum()}\nAll zero: {h.loc[outage, "total"].eq(0).all()}\nExcluded days: {(~valid).sum()}\n' in find('week7', 'Excluded days'), 'outage'
    assert outage.sum() == 133
    day = d.loc[valid, 'total']
    def calendar_matrix(index):
        phase = 2*np.pi*(index.day_of_year.to_numpy()-1)/365.2425; dow = index.day_of_week.to_numpy()
        return np.column_stack([np.ones(len(index))] + [(dow == j).astype(float) for j in range(1, 7)] + [f(k*phase) for k in (1, 2, 3) for f in (np.sin, np.cos)])
    A = calendar_matrix(day.index); coef = np.linalg.lstsq(A, day.to_numpy(), rcond=None)[0]
    monthly = pd.Series(day.to_numpy() - A@coef, index=day.index).resample('MS').mean(); assert monthly.notna().all()
    y = monthly.to_numpy(); n = len(y); yc = y - y.mean()                                    # the page's best single split, as a check of the series
    k = np.arange(6, n-6+1); S = np.r_[0, np.cumsum(yc)]; Q = np.r_[0, np.cumsum(yc*yc)]
    costs = Q[-1] - S[k]**2/k - (S[-1]-S[k])**2/(n-k); i = costs.argmin(); k0 = int(k[i])
    assert f'First month of new segment: {monthly.index[k0].date()}\nMeans: {round(y[:k0].mean())} {round(y[k0:].mean())}\nReduction in squared error: {round(float(Q[-1]-costs[i]))}\n' == find('week7', 'First month'), 'series'
    row = [r for r in find('week7', "20 ['").split('\n') if r.startswith('20 ')][0]
    cps = [pd.Timestamp(s) for s in re.findall(r"'([\d-]+)'", row)]; assert cps[0] == pd.Timestamp('2020-03-01') and len(cps) == 3
    try:
        import ruptures as rpt
        ends = rpt.Pelt(model='l2', min_size=6, jump=1).fit(y/np.std(y)).predict(pen=20)
        assert [monthly.index[j] for j in ends[:-1]] == cps
    except ImportError: pass
    edges = [monthly.index[0]] + cps + [monthly.index[-1] + pd.offsets.MonthBegin(1)]
    levels = [(a, b, float(monthly[(monthly.index >= a) & (monthly.index < b)].mean())) for a, b in zip(edges, edges[1:])]
    return monthly, levels, int(outage.sum()), pd.Timestamp('2026-11-13')

@page('week7')
def week7():
    import pandas as pd
    m, lev, hours, out = w7()
    t0, t1 = m.index[0], pd.Timestamp('2027-01-01'); lo, hi = float(m.min()), float(m.max())
    X = lambda t: 20 + (t - t0) / (t1 - t0) * 436; Y = scale(lo, hi, 244, 50); base = 282
    o = L(20, base, 460, base, ink(.5), 1.5) + L(20, Y(0), 460, Y(0), ink(.4), 1.3, '2 5')
    for yr in (2014, 2018, 2022, 2026):
        x = X(pd.Timestamp(f'{yr}-01-01')); o += L(x, base, x, base + 6, ink(.5), 1.5) + T(x, base + 23, yr, 15, DIM)
    pts = [(X(t), Y(v)) for t, v in m.items()]
    o += key(path(pts, BLUE, 2, extra='opacity=".85"')
             + T(22, 22, 'bicycles per day, calendar pattern removed', 15, DIM, 'start'))
    seg = ''.join(L(X(a), Y(v), X(b), Y(v), FG, 5) for a, b, v in lev)
    seg += ''.join(L(X(b), Y(v), X(b), Y(v2), ink(.8), 2, '4 4') for (a, b, v), (_, _, v2) in zip(lev[1:], lev[2:]))
    o += key(seg)
    (a, b, v), (_, _, v2) = lev[0], lev[1]; xs = X(b)
    o += key(R(xs - 13, Y(v) - 13, 26, Y(v2) - Y(v) + 26, tint(GOLD, .22), r=13) + L(xs, Y(v), xs, Y(v2), GOLD, 9) + C(xs, Y(v), 9, GOLD, GROUND, 2) + C(xs, Y(v2), 9, GOLD, GROUND, 2)
             + L(xs, Y(v2) + 14, xs, base - 4, GOLD, 1.6, '3 4') + T(xs - 10, base - 10, 'March 2020', 23, GOLD, 'end', w=800))
    xo = X(out); top = base - 46; assert top > max(y for x, y in pts if x > xo - 60) + 20      # the marker stays clear of the series
    o += key(L(xo, top, xo, base, RED, 3) + f'<path d="M{xo:.1f} {top:.1f}h-20l6 7l-6 7h20Z" fill="{RED}"/>'
             + T(xo - 28, base - 28, f'{hours} zero hours', 20, RED, 'end', w=800) + T(xo - 28, base - 10, 'excluded from the fit', 15, FG, 'end'))
    return o + cap('A lasting shift and a suspected outage'), f'Daily bicycle counts with the calendar pattern removed, as monthly means from 2012 to 2026, and the levels between the change points the chapter detects. The level drops sharply in March 2020 and rises again in two later steps. A flag marks November 2026, where {hours} recorded zero hours, a suspected sensor outage, were excluded from the fit.'

@page('thumb_week7')
def thumb_week7():
    import pandas as pd
    m, lev, _, out = w7(); t0, t1 = m.index[0], pd.Timestamp('2027-01-01')
    X = lambda t: 26 + (t - t0) / (t1 - t0) * 420; Y = scale(min(v for *_, v in lev), max(v for *_, v in lev), 262, 70)
    o = ''.join(L(X(a), Y(v), X(b) if b < t1 else 446, Y(v), FG, 24) for a, b, v in lev)
    (a, b, v), (_, _, v2) = lev[0], lev[1]
    return o + L(X(b), Y(v) - 12, X(b), Y(v2) + 12, GOLD, 30) + L(452, 250, 452, 330, RED, 12) + f'<path d="M452 250h-56l16 20l-16 20h56Z" fill="{RED}"/>', 'A level that steps down, then up.'
