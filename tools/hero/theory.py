"""Banner figures of the theory, preparation and toolbox pages (group C)."""
import json, math, re, sys
from functools import lru_cache
from hero.kit import (ROOT, RAW, W, H, FG, DIM, FAINT, PANEL, GROUND, CARD, INK, ink, tint, GOLD, GREEN, BLUE, RED,
                      page, key, T, R, L, C, path, arrow, tag, window, cap, scale, daily)

MID = ink(.72)

@lru_cache
def _blocks(name):
    sys.path.insert(0, str(ROOT/'tools'))
    from examples import blocks
    o = json.loads((ROOT/f'content/_out/{name}.json').read_text())
    return [(b['code'], o[b['key']]['out']) for b in blocks((ROOT/f'content/{name}.md').read_text())]
def code(name, n): return _blocks(name)[n-1][0]
def out(name, n):
    """Stored output of the n-th executable block of a page."""
    return _blocks(name)[n-1][1]
def find(name, s):
    """Stored output of the first block whose code contains s."""
    return next(o for c, o in _blocks(name) if s in c)
def nums(s): return [float(v) for v in re.findall(r'-?\d+\.?\d*(?:e-?\d+)?', s)]
def md(name): return (ROOT/f'content/{name}.md').read_text()


def chip(x, y, s, c=FG, size=16, fill=PANEL):
    w = len(s)*size*.56 + 24
    return R(x - w/2, y - size*.95, w, size*1.9, fill, c, 9, 2) + T(x, y + size*.35, s, size, FG, w=600)
def diamond(x, y, r, fill, stroke='none', sw=2): return path([(x, y-r), (x+r, y), (x, y+r), (x-r, y)], stroke, sw, fill, close=True)
def tick(x, y, c=GREEN, r=9):
    return C(x, y, r, c) + f'<path d="M{x-r*.45:.1f} {y+r*.05:.1f}l{r*.32:.1f} {r*.34:.1f}l{r*.6:.1f}-{r*.72:.1f}" fill="none" stroke="{INK}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
SUP = str.maketrans('-0123456789', '⁻⁰¹²³⁴⁵⁶⁷⁸⁹')
def minus(v, f='g'): return format(v, f).replace('-', '−')

def replay(name, upto):
    """Run the page's own Python blocks 1..upto in starter/ and return the namespace."""
    import contextlib, io, os
    import matplotlib; matplotlib.use('Agg')
    sys.path.insert(0, str(ROOT/'tools')); sys.path.insert(0, str(ROOT/'starter'))
    from examples import blocks
    ns = {'__name__': '__main__'}; old = os.getcwd(); os.chdir(ROOT/'starter')
    try:
        for i, b in enumerate(blocks(md(name)), 1):
            if b['session'] == 'main:python':
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()): exec(b['code'], ns)
            if i == upto: return ns
    finally: os.chdir(old)


# ---------------------------------------------------------------- theory pages

@page('inference')
def inference():
    k, n = map(int, re.search(r'successes, trials (\d+) (\d+)', out('inference', 10)).groups())
    priors = [(2, 2), (40, 2)]; mean = [(a + k)/(a + b + n) for a, b in priors]
    assert (k, n) == (33, 80) and [round(m, 4) for m in mean] == [nums(l)[2] for l in out('inference', 17).strip().split('\n')]
    def beta(a, b):
        c = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
        return lambda p: math.exp(c + (a - 1)*math.log(p) + (b - 1)*math.log(1 - p))
    X, base = scale(0, 1, 24, 456), 290; Y = lambda v: base - v*10.6
    grid = [i/160 for i in range(1, 160)] + [.997, .9995]
    curve = lambda f: [(X(0), base)] + [(X(p), Y(f(p))) for p in grid] + [(X(1), base)]
    dots = ''.join(C(170 + 15.2*(i % 20), 18 + 13.4*(i // 20), 4.8, BLUE if i < k else 'none', BLUE, 1.6) for i in range(n))
    s = key(T(22, 44, f'{k} of {n}', 30, FG, 'start', w=700) + T(24, 64, 'successes', 15, DIM, 'start') + dots)
    s += key(L(24, base, 456, base, ink(.5), 2) + ''.join(L(X(v), base, X(v), base + 6, ink(.5), 2) + T(X(v), base + 23, t, 15, DIM, a) for v, t, a in ((0, '0', 'start'), (.5, '0.5', 'middle'), (1, '1', 'end')))
             + path(curve(beta(2, 2))[1:-1], BLUE, 2.2, dash='6 5') + path(curve(beta(40, 2))[1:-1], GOLD, 2.2, dash='6 5')
             + T(28, 262, 'prior Beta(2,2)', 15, BLUE, 'start') + T(420, 128, 'prior Beta(40,2)', 15, GOLD, 'end'))
    f = beta(priors[0][0] + k, priors[0][1] + n - k); m = mean[0]
    s += key(path(curve(f), BLUE, 3, tint(BLUE, .3), close=True) + L(X(m), base, X(m), Y(f(m)), BLUE, 2.5) + T(X(m), 204, f'{m:.3f}', 27, BLUE, w=700))
    s += key(T(360, 170, '?', 34, GOLD, w=700) + T(360, 192, 'its posterior mean', 15, GOLD))      # the second mean is an exercise of the page
    return s + cap('Same data, a stronger prior: what changes?'), (
        f'{k} successes in {n} trials, combined with two priors. The prior Beta(2,2) gives a posterior mean of {m:.3f}. Where the strong prior Beta(40,2) puts the posterior mean is left as a question.')


@page('risk')
def risk():
    rows = [nums(l) for l in out('risk', 15).strip().split('\n')]; n = int(re.search(r'\nn=(\d+)', code('risk', 15))[1])
    worst = max(rows, key=lambda r: r[2])
    assert n == 30 and worst == [30, 0.0, 50.934] and len(rows) == 10 and all(r[1] == 0 for r in rows if r[0] >= n) and all(r[1] > 0 for r in rows if r[0] < n)
    X, base = scale(0, 100, 50, 460), 268; Y = lambda v: base - math.log(v/.6)/math.log(70/.6)*228
    pts = [(X(p), Y(r)) for p, _, r in rows]
    s = key(L(50, base, 460, base, ink(.5), 2) + ''.join(L(50, Y(v), 460, Y(v), FAINT, 1) + T(42, Y(v) + 5, v, 15, DIM, 'end') for v in (1, 10))
            + ''.join(T(X(p), 304, t, 15, DIM, a) for p, t, a in ((5, '5', 'middle'), (100, '100 features', 'end')))
            + T(58, 28, 'test risk, simulated', 17, BLUE, 'start', w=600))
    s += key(path([(pts[0][0], base)] + pts + [(pts[-1][0], base)], 'none', 0, tint(BLUE, .2), close=True) + path(pts, BLUE, 3.2) + ''.join(C(x, y, 4.6, BLUE, GROUND, 1.2) for x, y in pts))
    s += key(R(X(rows[0][0]), 274, X(n) - X(rows[0][0]), 9, 'none', tint(GREEN, .5), 3, 1.5) + R(X(n), 274, X(100) - X(n), 9, GREEN, r=3) + T(460, 258, 'training error 0', 15, GREEN, 'end', w=600))
    s += key(L(X(n), base, X(n), Y(worst[2]), GOLD, 2, '5 5') + C(X(n), Y(worst[2]), 9, GOLD, GROUND, 2.5)
             + T(X(n) + 18, Y(worst[2]) + 13, f'{worst[2]:.1f}', 32, GOLD, 'start', w=700) + T(X(n) + 18, Y(worst[2]) + 36, f'{n} features, {n} observations', 15, GOLD, 'start')
             + T(X(n), 304, n, 16, GOLD, w=700))
    return s + cap('Perfect training fit, disastrous prediction'), (
        f'Median test risk of least squares in a simulation with {n} observations, on a logarithmic axis, against the number of features. It peaks at {worst[2]:.1f} with exactly {n} features, where the training error first reaches zero, and falls again beyond.')


@page('density_clustering')
def density_clustering():
    import numpy as np
    from scipy.optimize import brentq
    from sklearn.mixture import GaussianMixture
    assert not re.search(r'^x\s*=', ''.join(code('density_clustering', i) for i in range(2, 10)), re.M)       # blocks 2 to 9 keep x
    rng = np.random.default_rng(2027); component = rng.integers(0, 2, 300)
    x = rng.normal(np.where(component == 0, 8, 17), 0.8)
    mix = GaussianMixture(n_components=2, n_init=5, random_state=2027).fit(x[:, None])
    eq = brentq(lambda t: mix.predict_proba([[t]])[0, 0] - .5, *sorted(mix.means_.ravel())); dens = float(np.exp(mix.score_samples([[eq]])[0]))
    o = out('density_clustering', 10)
    assert f'location {round(eq, 4)} responsibilities [0.5 0.5] density {dens:.3g}' in o and '12.7951' in o and '5.93e-07' in o
    mant, ex = f'{dens:.3g}'.split('e'); X, base = scale(4, 21, 24, 456), 262
    s = ''; order = np.argsort(mix.means_.ravel()); hills = ''
    for j in order:
        mu, sd, wt = float(mix.means_[j, 0]), float(mix.covariances_[j, 0, 0])**.5, float(mix.weights_[j])
        pdf = lambda t: wt*math.exp(-(t - mu)**2/(2*sd*sd))/(sd*math.sqrt(2*math.pi))
        pts = [(X(mu + sd*u/20), base - pdf(mu + sd*u/20)*760) for u in range(-80, 81, 2)]
        hills += path([(pts[0][0], base)] + pts + [(pts[-1][0], base)], BLUE, 3, tint(BLUE, .3), close=True) + T(X(mu), 304, f'{mu:.2f}', 16, BLUE, w=600)
    assert sorted(f'{float(m):.2f}' for m in mix.means_.ravel()) == ['17.04', '8.06'] and 'means [17.04  8.06]' in o
    rug = f'<path d="{"".join(f"M{X(v):.1f} {base + 6}v13" for v in sorted(x))}" stroke="{BLUE}" stroke-width="1.3" opacity=".8"/>'
    s += key(L(24, base, 456, base, ink(.5), 2) + rug + T(24, 36, f'{len(x)} simulated points', 17, FG, 'start', w=600))
    s += key(hills)
    xe = X(eq)
    s += key(L(xe, 172, xe, base - 12, GOLD, 2.5, '5 5') + f'<path d="M{xe:.1f} {base-11}a11 11 0 0 0 0 22Z" fill="{BLUE}"/><path d="M{xe:.1f} {base-11}a11 11 0 0 1 0 22Z" fill="{CARD}"/>' + C(xe, base, 11, 'none', GOLD, 3)
             + T(xe, 136, '50/50', 34, GOLD, w=700) + T(xe, 160, 'either cluster', 15, DIM))
    s += key(T(xe, 304, f'density {mant} × 10{str(int(ex)).translate(SUP)}', 16, GOLD, w=600))
    return s + cap('Equally likely clusters. Almost no data.'), (
        f'Two fitted Gaussian hills over {len(x)} simulated points, centred near {float(mix.means_[order[0], 0]):.2f} and {float(mix.means_[order[1], 0]):.2f}. At {eq:.4f} a point is equally likely to belong to either cluster, yet the fitted density there is only {dens:.3g}.')


@page('highdim')
def highdim():
    dims = [2, 5, 10, 20]; frac = [math.exp(d/2*math.log(math.pi) - math.lgamma(1 + d/2) - d*math.log(2)) for d in dims]
    assert [f'{d} {f:.4g}' for d, f in zip(dims, frac)] == out('highdim', 9).strip().split('\n')[:4]
    per = round(frac[3]*1e8, 1); assert per == 2.5 and abs(frac[0] - math.pi/4) < 1e-12
    text = [f'{frac[0]:.1%}', f'{frac[1]:.1%}', f'{frac[2]:.2%}', f'{per}']
    s, side = '', 114
    for i, (d, f) in enumerate(zip(dims, frac)):
        ox, oy = 22 + 232*(i % 2), 22 + 140*(i // 2); cx, cy = ox + side/2, oy + side/2; r = side*math.sqrt(f/math.pi)
        g = R(ox, oy, side, side, tint(BLUE, .2), BLUE, 3, 2.5)
        g += C(cx, cy, max(r - .75, 0), GOLD, GOLD) if r > .5 else T(cx, cy - 2, 'too small', 15, DIM) + T(cx, cy + 16, 'to draw', 15, DIM)
        tx = ox + side + 13
        g += T(tx, oy + 34, f'd = {d}', 17, DIM, 'start') + T(tx, oy + 70, text[i], 28, GOLD if i == 3 else FG, 'start', w=700)
        if i == 3: g += T(tx, oy + 96, 'in 10' + '8'.translate(SUP), 17, GOLD, 'start', w=600)
        s += key(g)
    s += T(240, 314, 'gold area = share of the cube inside the ball', 15, MID)
    return s + cap('The ball vanishes inside the cube'), (
        f'The share of a cube filled by its inscribed ball, drawn as a gold area inside a square: {text[0]} in 2 dimensions, {text[1]} in 5, {text[2]} in 10, and about {per} parts in 100 million in 20 dimensions, too small to draw.')


@page('xai')
def xai():
    ns = replay('xai', 16); F, phi = list(ns['F']), [float(v) for v in ns['phi']]
    base = float(ns['boost'].predict(ns['background']).mean()); pred = float(ns['boost'].predict(ns['Xte'][ns['i']:ns['i'] + 1])[0]); rec = int(ns['day']['total'])
    o = out('xai', 16)
    assert f'recorded: {rec}  predicted: {round(pred)}' in o and f'background: {round(base)}' in o and str({f: round(v) for f, v in zip(F, phi)}) in o
    assert (round(base), round(pred), rec) == (2404, 4837, 3832) and abs(base + sum(phi) - pred) < 1e-6 and str(ns['day']['date'].date()) == '2025-08-25'
    X = scale(0, 5000, 140, 452); y0, rh, bh = 20, 33, 23; s = ''
    row = lambda i: y0 + i*rh
    s += key(T(128, row(0) + 17, 'average', 15, DIM, 'end') + R(140, row(0), X(base) - 140, bh, BLUE, r=3) + T(X(base) + 8, row(0) + 19, round(base), 22, FG, 'start', w=700)
             + T(452, row(0) + 17, '25 Aug 2025', 15, MID, 'end'))
    g, at = '', base
    for i, (f, v) in enumerate(zip(F, phi), 1):
        a, b = sorted((X(at), X(at + v))); y = row(i)
        g += T(128, y + 17, f, 15, DIM, 'end', mono=True) + L(X(at), y - rh + bh, X(at), y + bh, ink(.4), 1.2)
        g += R(a, y, max(b - a, 3), bh, BLUE, r=3) if v > 0 else R(a, y, max(b - a, 3), bh, GROUND, BLUE, 3, 2)
        lab = ('+' if v > 0 else '−') + str(abs(round(v)))
        g += T(a - 7, y + 17, lab, 16, FG, 'end') if b > 400 else T(b + 7, y + 17, lab, 16, FG, 'start')
        at += v
    s += key(g)
    y = row(6) + 4
    s += key(L(X(pred), row(5) + bh, X(pred), y, ink(.4), 1.2) + T(128, y + 19, 'predicted', 15, GOLD, 'end', w=600) + R(140, y, X(pred) - 140, 27, GOLD, r=3) + T(X(pred) - 9, y + 21, round(pred), 22, INK, 'end', w=700))
    y += 36; xr, xp = X(rec), X(pred)
    s += key(T(128, y + 19, 'recorded', 15, BLUE, 'end', w=600) + R(140, y, xr - 140, 27, 'none', BLUE, 3, 2.5) + T(xr - 9, y + 21, rec, 22, BLUE, 'end', w=700)
             + L(xr + 4, y + 13.5, xp, y + 13.5, RED, 2.5, '5 4') + L(xp, y - 9, xp, y + 22, RED, 2.5) + T(452, y + 46, f'misses by {round(pred) - rec}', 17, RED, 'end', w=700) + T(140, y + 46, 'values rounded', 15, MID, 'start'))
    return s + cap('The explanation adds up. The prediction misses.'), (
        f'Shapley values for 25 August 2025 as a waterfall: from the average prediction {round(base)}, five contributions lead to the prediction {round(pred)}. The values shown are rounded; the unrounded contributions plus the average equal the prediction exactly. The count recorded that day was {rec}, so the prediction misses by {round(pred) - rec}.')


@page('neural')
def neural():
    import numpy as np
    tent = lambda x: 2*np.maximum(x, 0) - 4*np.maximum(x - 0.5, 0)
    xs = np.linspace(0, 1, 100001); o = xs.copy(); pieces = []
    for layers in range(1, 4):
        o = tent(o); pieces.append(1 + int((np.diff(np.sign(np.diff(o))) != 0).sum()))
    lines = out('neural', 25).split('\n')
    assert pieces == [2, 4, 8] and all(f'{p:3d} linear pieces' in l and l.startswith(f'{i} layers') for i, (p, l) in enumerate(zip(pieces, lines), 1))
    X = scale(0, 1, 116, 356); s = ''
    for i, p in enumerate(pieces):
        top, hgt = 26 + 98*i, 68; c = GOLD if i == 2 else BLUE
        x = np.linspace(0, 1, p + 1); v = x.copy()
        for _ in range(i + 1): v = tent(v)
        assert set(np.round(v, 9)) == {0.0, 1.0}                                 # the breakpoints are k / 2^layers
        pts = [(X(a), top + hgt - b*hgt) for a, b in zip(x, v)]
        g = L(104, top + hgt, 368, top + hgt, FAINT, 1.5) + path(pts, 'none', 0, tint(c, .22), close=True) + path(pts, c, 4 if i < 2 else 4.5, extra='stroke-linecap="round"')
        g += ''.join(C(a, b, 4.2, FG, GROUND, 1.2) for a, b in pts[1:-1])
        g += T(20, top + 44, f'{i + 1} layer{"s" * (i > 0)}', 17, FG, 'start', w=600) + T(416, top + 44, p, 34, c, w=700) + T(416, top + 64, 'pieces', 15, DIM)
        s += key(g)
    return s + cap('Two units per layer double the pieces'), (
        'A two-unit layer that folds the interval, composed with itself: one layer gives {} linear pieces, two layers give {} and three layers give {}.'.format(*pieces))


@page('statistical_english')
def statistical_english():
    n, delta = 100, 0.05; t = math.sqrt(math.log(2/delta)/(2*n))
    assert f'n =   100  delta = 0.050' in out('statistical_english', 1).split('\n')[0] and f'Hoeffding: within {t:.3f}' in out('statistical_english', 1).split('\n')[0]
    assert f'{t:.3f}' == '0.136' and 'with probability at least ninety-five percent' in md('statistical_english')
    x0, cw, by = 30, 16.8, 176
    seg = [(0, 'P(', BLUE), (2, '|X − μ|', FG), (10, f'≤ {t:.3f}', GOLD), (17, ')', BLUE), (19, f'≥ {1 - delta:.2f}', BLUE)]
    at = lambda i: x0 + i*cw
    s = key(T(24, 28, 'you hear', 15, MID, 'start') + chip(190, 62, f'with probability at least {1 - delta:.0%}', BLUE, 17))
    s += key(''.join(chip(x, 264, w, c) for x, w, c in ((90, 'the average', FG), (239, f'is within {t:.3f}', GOLD), (388, 'of the mean', FG))) + T(240, 308, f'Hoeffding: {n} independent values in [0, 1]', 15, MID))
    link = lambda p, q, c: f'<path d="M{p[0]:.1f} {p[1]}C{p[0]:.1f} {(p[1]+q[1])/2} {q[0]:.1f} {(p[1]+q[1])/2} {q[0]:.1f} {q[1]}" fill="none" stroke="{c}" stroke-width="2.2"/>' + C(q[0], q[1], 3.6, c)
    s += key(T(24, by - 48, 'you write', 15, MID, 'start') + R(16, by - 38, 448, 56, PANEL, r=12) + ''.join(T(at(i), by, w, 28, c, 'start', mono=True, w=700) for i, w, c in seg) + L(at(3) + 1.5, by - 25, at(4) - 1.5, by - 25, FG, 2.6))
    s += key(link((300, 79), (at(22), by - 40), BLUE) + link((90, 248), (at(3.5), by + 20), ink(.75)) + link((388, 248), (at(7.5), by + 20), ink(.75)) + link((239, 248), (at(13.5), by + 20), GOLD))
    return s + cap('Hear the words. Write the inequality.'), (
        f'A spoken sentence linked to its formula: with probability at least {1 - delta:.0%}, the average is within {t:.3f} of the mean, which is written P(|X bar minus mu| ≤ {t:.3f}) ≥ {1 - delta:.2f}. The radius {t:.3f} is the Hoeffding bound for {n} independent values between 0 and 1.')


# ---------------------------------------------------------------- preparation

@page('first_steps')
def first_steps():
    steps = ('Start the journey in the village', 'Buy an iron sword before leaving the village')
    text = md('first_steps'); assert all(f'-m "{x}"' in text for x in steps) and '-gold 50' in text and '+gold 80' in text
    m = lambda x, y, t, c=FG, size=17, w=600: T(x, y, t, size, c, 'start', mono=True, w=w)
    s = key(L(90, 70, 390, 70, FAINT, 4))
    s += key(''.join(C(x, 70, 24, c) + T(x, 77, n, 20, INK, w=700) for x, n, c in ((90, 1, BLUE), (240, 2, BLUE), (390, 3, GOLD))))
    s += key(''.join(T(x, 118, n, 16, DIM) for x, n in ((90, 'village'), (240, 'iron sword'), (390, 'forest'))))
    s += key(window(60, 142, 360, 158))
    s += key(m(84, 204, '  level 1', DIM) + R(74, 214, 332, 27, tint(RED, .25)) + m(84, 233, '- gold 50', RED) + R(74, 245, 332, 27, tint(GREEN, .25)) + m(84, 264, '+ gold 80', GREEN) + m(84, 290, '  place village', DIM))
    return s + cap('Save. Compare. Go back.'), 'Three saves of a small game on a line, and below them the difference between two saves: gold 50 was replaced by gold 80.'


@page('chance')
def chance():
    import numpy as np
    rng = np.random.default_rng(2027); rng.random(5); rng.random(100_000)
    found = (rng.random((10_000, 20)) < 0.1).sum(axis=1); none = (found == 0).mean()
    assert f'fraction with no sword : {none}' in out('chance', 3)                 # the same players as on the page
    h = [(found == k).mean() for k in range(7)]; top = max(h); y0 = 268; Y = lambda v: y0 - 200*v/top
    s = key(L(40, y0, 440, y0, DIM, 2))
    s += key(''.join(R(52 + 55*k, Y(v), 44, y0 - Y(v), GOLD if k == 0 else BLUE, r=3) + T(74 + 55*k, y0 + 22, k, 17, FG, w=600) for k, v in enumerate(h)))
    s += key(T(74, Y(h[0]) - 12, f'{100*none:.0f}%', 24, GOLD, w=700)) + T(240, 310, 'swords found in 20 boxes', 16, DIM)
    return s + cap('Unlucky, or unfair?'), f'Simulated players who each open 20 boxes: bars show how many swords they find. {100*none:.0f} percent find none.'


@page('setup')
def setup():
    import importlib.util, os
    text = md('setup'); cmds = ['uv sync', 'uv run pytest -q']
    assert '\n'.join(cmds) + '\nuv run python labs/lab1_figure.py' in text
    old = os.getcwd(); os.chdir(ROOT/'starter'); sys.path.insert(0, str(ROOT/'starter'))
    try:
        spec = importlib.util.spec_from_file_location('test_snapshot', ROOT/'starter/tests/test_snapshot.py'); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        tests = [k for k, v in vars(mod).items() if k.startswith('test_') and callable(v)]
        for k in tests: getattr(mod, k)()                                        # an AssertionError here stops the drawing
    finally: os.chdir(old)
    summary = f'{len(tests)} passed'; assert f'| uv run pytest -q | {summary} |' in text and 'bridge-lab' in text
    m = lambda x, y, t, c=FG, size=16, w=500: T(x, y, t, size, c, 'start', mono=True, w=w)
    s = key(window(20, 14, 440, 226) + T(240, 37, 'bridge-lab', 15, MID, mono=True))
    s += key(''.join(m(42, 78 + 32*i, '$', BLUE, w=700) + m(64, 78 + 32*i, c) for i, c in enumerate(cmds)))
    s += key(m(42, 140, '.'*len(tests), GREEN, 20, 700))
    s += key(m(42, 186, summary, GREEN, 32, 700) + m(42, 222, '$', BLUE, w=700) + R(64, 207, 10, 19, ink(.75), r=1))
    s += key(''.join(tick(x, 276, r=11) + T(x + 20, 282, k[5:].replace('_', ' '), 17, FG, 'start', w=600) for x, k in zip((66, 316), tests)))
    return s + cap('Two checks before the first class'), (
        f'A terminal in the project folder: after uv sync, the command uv run pytest -q reports {summary}. The tests are named ' + ' and '.join(tests) + '.')


@page('python')
def python():
    import csv
    with (RAW/'fremont_hourly.csv').open(newline='', encoding='utf-8') as f: first = next(csv.DictReader(f))
    record = dict(first); backup = record; backup['total'] = 'missing'
    assert 'backup = record\nbackup["total"] = "missing"' in code('python', 20) and out('python', 20) == f'{record["total"]} {backup is record}\n' and first['total'] == '13'
    m = lambda x, y, t, c=FG, size=16, w=500, a='start': T(x, y, t, size, c, a, mono=True, w=w)
    box = R(196, 26, 260, 150, ink(.1), ink(.6), 12, 2) + T(444, 48, 'one dict', 15, MID, 'end')
    box += m(214, 74, '…', MID, 17)
    for i, kname in enumerate(('total', 'nb', 'sb')):
        y = 102 + 30*i; box += m(214, y, f"'{kname}':", DIM, 17)
        if kname == 'total': box += m(304, y, f"'{first[kname]}'", MID, 17) + L(302, y - 6, 346, y - 6, RED, 2.5)
        else: box += m(304, y, f"'{record[kname]}'", FG, 17)
    s = key(box)
    name = lambda y, t, c: R(24, y, 112, 42, GROUND, c, 9, 2.5) + m(80, y + 27, t, FG, 19, 700, 'middle')
    s += key(name(44, 'record', BLUE) + arrow((136, 65), (200, 92), BLUE, 3, gap=3))
    s += key(name(116, 'backup', GOLD) + arrow((136, 137), (200, 110), GOLD, 3, gap=3))
    s += key(m(352, 102, f"'{record['total']}'", GOLD, 17, 700))
    s += key(R(24, 198, 432, 114, PANEL, r=12) + m(42, 228, 'backup["total"] = "missing"') + m(42, 260, 'record["total"]', DIM) + m(42, 292, 'backup is record', DIM)
             + m(438, 260, f'→ "{record["total"]}"', GOLD, 17, 700, 'end') + m(438, 292, f'→ {backup is record}', GOLD, 17, 700, 'end'))
    return s + cap('Two names, one dictionary'), (
        'The names record and backup both point to one dictionary. Writing "missing" through backup changes what record shows, and backup is record is True.')


@page('numpy_pandas')
def numpy_pandas():
    import numpy as np
    a = daily()[0][['nb', 'sb']].head(4).to_numpy(); mean = a.mean(axis=0); res = a - mean
    o = find('numpy_pandas', 'print(centred.mean(axis=0))')
    assert a.shape == (4, 2) and mean.shape == (2,) and str(res) + '\n' + str(res.mean(axis=0)) + '\n' == o and (res.mean(axis=0) == 0).all()
    cw, ch, y0, gx = 56, 46, 56, (36, 184, 332)
    def grid(x, vals, fill, stroke, fg=FG, dash=''):
        return ''.join(R(x + cw*j + 2, y0 + ch*i + 2, cw - 4, ch - 4, fill, stroke, 5, 1.6, f'stroke-dasharray="{dash}"' if dash and i else '') + T(x + cw*(j + .5), y0 + ch*(i + .5) + 6, minus(v), 16, fg, w=600)
                       for i, r in enumerate(vals) for j, v in enumerate(r))
    lab = lambda i, t, c=DIM: T(gx[i] + cw, 44, t, 16, c, mono=True)
    shape = lambda i, t, c=FG: T(gx[i] + cw, y0 + 4*ch + 26, t, 18, c, mono=True, w=700)
    s = key(grid(gx[0], a, tint(BLUE, .25), tint(BLUE, .8)) + lab(0, 'a') + shape(0, str(a.shape).replace(' ', '')))
    s += key(T(166, y0 + 2*ch + 10, '−', 30, FG, w=700) + grid(gx[1], [mean], GOLD, GOLD, INK) + lab(1, 'a.mean(axis=0)', GOLD) + shape(1, str(mean.shape) + '→' + str(a.shape).replace(' ', ''), GOLD))
    ghost = ''.join(R(gx[1] + cw*j + 2, y0 + ch*i + 2, cw - 4, ch - 4, tint(GOLD, .1), GOLD, 5, 1.6, 'stroke-dasharray="4 4"') + T(gx[1] + cw*(j + .5), y0 + ch*(i + .5) + 6, minus(v), 16, GOLD, w=600)
                    for i in range(1, 4) for j, v in enumerate(mean))
    s += key(ghost)
    s += key(T(314, y0 + 2*ch + 10, '=', 30, FG, w=700) + grid(gx[2] + 8, res, tint(BLUE, .25), tint(BLUE, .8)) + T(gx[2] + 8 + cw, 44, 'centred', 16, DIM, mono=True) + T(gx[2] + 8 + cw, y0 + 4*ch + 26, str(res.shape).replace(' ', ''), 18, FG, mono=True, w=700))
    s += key(tick(108, 300) + T(126, 306, f'column means of the result: {minus(res.mean(axis=0)[0])} and {minus(res.mean(axis=0)[1])}', 17, GREEN, 'start', w=600))
    return s + cap('One row of means stretches over four'), (
        'Broadcasting: a table of four rows and two columns minus its two column means. The single row of means, ' + ' and '.join(map(str, mean)) + ', is stretched over all four rows, and the centred result has column means of zero.')


@page('plotting')
def plotting():
    d = daily()[2]; clean = d.loc[d.hours_missing.eq(0)]
    assert len(d) - len(clean) == int(out('plotting', 2).split('\n')[0].split(': ')[1]) == 17
    annual = clean.groupby(clean.date.dt.year).total.mean().loc[[2019, 2025]]; v = [float(annual[2019]), float(annual[2025])]
    assert [f'{x:.1f}' for x in v] == ['3257.4', '2825.9'] and '2019    3257.4\n2025    2825.9' in out('plotting', 11)
    lims = [(min(v) - 100, max(v) + 100), (0, max(v) + 100)]; assert 'ylim=(annual.min()-100,annual.max()+100)' in code('plotting', 11) and 'ylim=(0,annual.max()+100)' in code('plotting', 11)
    top, base = 62, 236; s = ''
    for k, ((lo, hi), px, c, word) in enumerate(zip(lims, (24, 256), (RED, GREEN), (f'axis starts at {lims[0][0]:.0f}', 'axis starts at 0'))):
        Y = scale(lo, hi, base, top); ratio = (v[0] - lo)/(v[1] - lo)
        g = R(px, top - 14, 200, base - top + 14, ink(.06), r=8) + T(px + 100, 34, word, 16, c, w=600)
        for j, (yr, val) in enumerate(zip((2019, 2025), v)):
            x = px + 26 + 86*j
            g += R(x, Y(val), 62, base - Y(val), BLUE, r=3) + T(x + 31, Y(val) - 7, f'{val:.1f}', 16, FG, w=600) + T(x + 31, base + 20, yr, 15, DIM)
        if k == 0: g += path([(px, base)] + [(px + 8 + 8*i, base + (4 if i % 2 else -4)) for i in range(24)] + [(px + 200, base)], RED, 2.5)
        else: g += L(px, base, px + 200, base, GREEN, 2.5)
        s += key(g, 1 + k) + key(T(px + 100, 296, f'{ratio:.{1 if k == 0 else 2}f}× as tall', 22, c, w=700), 3 + k)
    r = [(v[0] - lo)/(v[1] - lo) for lo, _ in lims]
    return s + cap('Same numbers. Different impression.'), (
        f'The same two yearly means, {v[0]:.1f} for 2019 and {v[1]:.1f} for 2025, drawn twice. With the axis starting at {lims[0][0]:.0f} the first bar is {r[0]:.1f} times as tall as the second; with the axis starting at zero it is {r[1]:.2f} times as tall.')


# ---------------------------------------------------------------- toolbox and cheatsheet

@page('cleaning')
def cleaning():
    hours = [23, 12]
    dist = [math.hypot(math.cos(h*2*math.pi/24) - 1, math.sin(h*2*math.pi/24)) for h in hours]
    assert 'hours = np.array([23,12])' in code('cleaning', 10) and out('cleaning', 10).split('\n')[1] == f'[{dist[0]:.3f} {dist[1]:.0f}.   ]'
    cx, cy, r = 152, 168, 128
    P = lambda h, k=1.0, dx=0, dy=0: (cx + r*k*math.sin(h*2*math.pi/24) + dx, cy - r*k*math.cos(h*2*math.pi/24) + dy)
    face = C(cx, cy, r, ink(.08), ink(.6), 3)
    face += ''.join(L(*P(h, .91 if h % 6 else .84), *P(h, .985), ink(.65), 1.8 if h % 6 else 3.5) for h in range(24))
    s = key(face + C(cx, cy, 4, ink(.6)) + T(*P(0, .66, 0, 6), '0', 20, FG, w=700))
    s += key(C(*P(12), 9, BLUE, GROUND, 2) + T(*P(12, .66, 0, 6), '12', 20, BLUE, w=700)
             + L(322, 172, 448, 172, FAINT, 1.5) + T(385, 212, 'noon to midnight', 17, BLUE, w=600) + T(385, 250, '?', 34, BLUE, w=700) + T(385, 274, f'as numbers: {hours[1]} apart', 15, DIM))
    s += key(L(*P(0), *P(23), GOLD, 8) + C(*P(23), 10, GROUND, GOLD, 4.5) + C(*P(0), 9, FG, GROUND, 2) + T(*P(23, .74, -10, 10), '23', 20, GOLD, w=700)
             + T(385, 78, '23:00 to midnight', 17, GOLD, w=600) + T(385, 116, f'{dist[0]:.3f}', 34, GOLD, w=700) + T(385, 140, f'as numbers: {hours[0]} apart', 15, DIM))
    return s + cap('Eleven at night is close to midnight'), (
        f'A 24-hour clock drawn as a circle. Measured across the circle, 23:00 lies {dist[0]:.3f} from midnight, although as plain numbers the hours are {hours[0]} apart. The distance from noon, {hours[1]} apart as numbers, is left as a question.')


@page('tuning')
def tuning():
    import numpy as np
    from itertools import product
    rng = np.random.default_rng(2027)
    grid = np.array(list(product(np.linspace(0, 1, 5), repeat=3))); random = rng.uniform(0, 1, grid.shape)
    best = .37; assert 'return (a[:,0]-.37)**2' in code('tuning', 2)
    loss = lambda a: (a[:, 0] - best)**2
    stat = [(name, len(a), len(np.unique(a[:, 0])), round(float(loss(a).min()), 6)) for name, a in (('grid', grid), ('random', random))]
    assert '\n'.join(' '.join(map(str, r)) for r in stat) + '\n' == out('tuning', 2) and stat[0][1:3] == (125, 5) and stat[1][1:3] == (125, 125)
    per = len(grid)//len({tuple(p[:2]) for p in grid.tolist()}); assert per == 5
    s = ''
    for k, (a, px, title) in enumerate(((grid, 24, f'grid, {per} trials per dot'), (random, 256, 'random'))):
        X, Y = scale(0, 1, px + 16, px + 184), scale(0, 1, 196, 60)
        two = sorted({(round(float(p[0]), 6), round(float(p[1]), 6)) for p in a})
        g = R(px, 44, 200, 168, ink(.07), r=8) + T(px + 200, 32, title, 17, FG, 'end', w=600)
        g += ''.join(C(X(u), Y(w), 6.5 if k == 0 else 3.4, BLUE, GROUND, 1) for u, w in two)
        vals = sorted(set(a[:, 0].tolist()))
        g += f'<path d="{"".join(f"M{X(u):.1f} 220v20" for u in vals)}" stroke="{BLUE}" stroke-width="{6 if k == 0 else 1.5}" stroke-linecap="round"/>'
        s += key(g, 1 + k) + key(L(X(best), 40, X(best), 246, GOLD, 2.5, '6 4') + (T(X(best), 32, f'best {best}', 15, GOLD, w=600) if k == 1 else ''), 3) \
            + key(T(px + 100, 276, f'{len(vals)} values', 26, GOLD if k == 0 else BLUE, w=700), 4 + k)
    s += T(240, 304, f'{len(grid)} trials each, simulated; across: the one setting that matters', 15, MID)
    return s + cap('125 grid trials, only five distinct values'), (
        f'Two searches of {stat[0][1]} trials over three settings of which only one matters, simulated. Each grid dot stands for {per} trials. Seen along that setting, the grid tries only {stat[0][2]} different values and misses the best value {best}, while random search tries {stat[1][2]} different values.')


@page('finding_data')
def finding_data():
    import numpy as np
    rng = np.random.default_rng(2027); rows = []
    for n in [1, 10, 100]:
        public = rng.binomial(200, .7, size=(3000, n))/200; private = rng.binomial(200, .7, size=(3000, n))/200
        i = public.argmax(axis=1); row = np.arange(len(i)); rows.append((n, float(public[row, i].mean()), float(private[row, i].mean())))
    assert ''.join(f'{n} {round(a, 3)} {round(b, 3)}\n' for n, a, b in rows) == out('finding_data', 2) and all(f'{b:.2f}' == '0.70' for *_, b in rows)
    runs = 3000; assert code('finding_data', 2).count(f'rng.binomial(200,.7,size=({runs},n))') == 2
    X = scale(.68, .80, 150, 392); x7 = X(.70)
    s = key(L(x7, 62, x7, 270, BLUE, 2, '5 5') + T(x7 - 66, 48, 'mean private 0.70', 16, BLUE, 'start', w=600) + ''.join(T(20, y + 6, f'{n} model{"s" * (n > 1)}', 17, FG, 'start', w=600) for (n, *_), y in zip(rows, (104, 172, 240))))
    for j, ((n, pub, pri), y) in enumerate(zip(rows, (104, 172, 240))):
        g = L(X(pri), y, X(pub), y, tint(GOLD, .5), 11) + diamond(X(pub), y, 17, GOLD, GROUND, 2) + C(X(pri), y, 9, BLUE, GROUND, 2)
        g += T(X(pub) + 25, y + 9, f'{pub:.3f}', 26, GOLD, 'start', w=700)
        s += key(g)
    s += key(T(456, 48, 'mean best public', 16, GOLD, 'end', w=600) + T(240, 304, f'{runs:,} simulated runs, every model right 70% of the time', 15, MID))
    return s + cap('The best of 100 only looks better'), (
        f'Simulated leaderboard, means over {runs:,} runs. Every model is right 70% of the time. The mean of the best public score among 1, 10 and 100 models is ' + ', '.join(f'{a:.3f}' for _, a, _ in rows) + ', while the mean private score of the chosen model stays at 0.70.')


@page('cheatsheet')
def cheatsheet():
    import z3
    x = z3.Int('x'); sol = z3.Solver(); sol.add((x >= 50) != (x > 50)); r = sol.check(); v = sol.model()[x].as_long()
    assert out('cheatsheet', 5).strip() == f'{r} [x = {v}]' == 'sat [x = 50]'
    X = lambda u: 62 + (u - 47)*60; rng_ = range(47, 54); s = ''
    s += key(R(X(v) - 42, 50, 84, 214, tint(GOLD, .16), GOLD, 10, 2, 'stroke-dasharray="5 5"') + T(X(v), 38, f'x = {v}', 24, GOLD, w=700), 3)
    for k, (expr, keep, y) in enumerate((('x >= 50', lambda u: u >= 50, 108), ('x > 50', lambda u: u > 50, 214))):
        first = min(u for u in rng_ if keep(u))
        g = T(20, y - 30, expr, 21, FG, 'start', mono=True, w=700).replace('<text ', '<text style="font-variant-ligatures:none" ') + L(X(47) - 20, y, 456, y, FAINT, 2) + arrow((X(first), y), (462, y), BLUE, 6)
        for u in rng_:
            if u == v: g += C(X(u), y, 13, GOLD, FG, 2.5) if keep(u) else C(X(u), y, 12, GROUND, RED, 3.5) + path([(X(u) - 5, y - 5), (X(u) + 5, y + 5)], RED, 3) + path([(X(u) - 5, y + 5), (X(u) + 5, y - 5)], RED, 3)
            else: g += C(X(u), y, 11, BLUE, GROUND, 2) if keep(u) else C(X(u), y, 7, GROUND, ink(.45), 2)
        g += T(X(v), y + 36, 'kept' if keep(v) else 'dropped', 16, GREEN if keep(v) else RED, w=700)
        s += key(g, k + 1)
    s += key(''.join(T(X(u), 286, u, 15, GOLD if u == v else DIM, w=700 if u == v else 500) for u in (rng_[0], v, rng_[-1])) + T(240, 312, f'Z3 finds the one difference: {r} [x = {v}]', 15, MID, mono=True), 4)
    return s + cap('One symbol changes which rows survive'), (
        'Two number lines for the filters x >= 50 and x > 50. They agree everywhere except at x = 50, which the first keeps and the second drops. The solver Z3 returns exactly this value.')
