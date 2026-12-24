"""The home page map, and the term calendar for the course site."""
import datetime as dt
from .kit import *

STOPS = [('week1', 'Rerun'), ('week2', 'Delegate'), ('week3', 'Data'), ('week4', 'Chance'), ('week5', 'Models'), ('week6', 'Proof'), ('week7', 'Change')]

@page('index')
def index():
    h = daily()[0]; h = h[h.timestamp.dt.dayofweek < 5]; m = h.groupby(h.timestamp.dt.hour)['total'].mean()
    assert m.idxmax() == 17 and m[8] > m[7] > m[12]                             # two commuter peaks
    o = ''
    for i, v in m.items():                                                      # the faint skyline: 24 hourly means
        hgt = v / m.max() * 74; o += R(28 + i*17.8, 316 - hgt, 13.4, hgt, tint(BLUE, .4), r=2)
    X, top, bot = [58, 179, 300, 421], 62, 176
    pos = [(x, top) for x in X] + [(x, bot) for x in X[:0:-1]]; sea = (X[0], bot)
    o += f'<path d="M{X[0]} {top}H{X[3]}C486 {top} 486 {bot} {X[3]} {bot}H{X[0]}" fill="none" stroke="{ink(.42)}" stroke-width="4" stroke-dasharray="1 11" stroke-linecap="round"/>'
    for n, ((p, name), (x, y)) in enumerate(zip(STOPS, pos), 1):
        c = GOLD if n <= 3 else GREEN if n <= 6 else BLUE
        o += key(f'<a href="{p}.html" aria-label="Week {n}: {name}">' + C(x, y, 35, 'none', FG, 2.5, 'class="ring"') + C(x, y, 28, c, CARD, 2.2)
                 + T(x, y + 7.5, f'{n:02d}', 21, INK, w=700) + T(x, y + 53, name, 18, FG, w=700) + '</a>')
    x, y = sea
    o += key('<a href="#theory" aria-label="Seattle: reading to be determined">' + C(x, y, 35, 'none', FG, 2.5, 'class="ring"') + C(x, y, 28, GROUND, GOLD, 3)
             + path([(x-10, y+13), (x-10, y-14)], FG, 2.5) + path([(x-10, y-14), (x+13, y-7), (x-10, y+1)], GOLD, 1, GOLD, close=True) + T(x, y + 53, 'Seattle', 18, GOLD, w=700) + '</a>')
    return o + cap('Behind it: crossings on a weekday, hour by hour'), 'Course map with links to the seven weeks and to the theory pages. Behind it, the mean number of weekday crossings of the bridge for each hour, highest at 8:00 and 17:00.'

@page('course_home')
def course_home():
    """Seven weeks (Monday and Wednesday), days without class, Seattle. Dates are those of the course site."""
    D = lambda m, d: dt.date(2027, m, d); weeks = [(D(2,22), D(2,24)), (D(3,3), D(3,8)), (D(3,10), D(3,15)), (D(3,17), D(3,22)), (D(3,24), D(3,29)), (D(3,31), D(4,7)), (D(4,19), D(4,21))]
    classes = {d: n for n, w in enumerate(weeks, 1) for d in w}
    assert len(classes) == 14 and all(d.weekday() in (0, 2) for d in classes)
    months = [(2, 'Feb'), (3, 'Mar'), (4, 'Apr'), (5, 'May'), (6, 'Jun'), (7, 'Jul'), (8, 'Aug')]
    off, sea = {D(3,1), D(4,5), D(4,12), D(4,14)}, {D(7,25) + dt.timedelta(i) for i in range(14)}
    o = ''; x0, y0, cw, rh = 62, 34, 13.2, 39; num = 0
    for r, (m, name) in enumerate(months):
        y = y0 + r*rh; o += T(x0 - 16, y + 6, name, 17, DIM, 'end', w=600); g = ''
        last = (dt.date(2027 + m//12, m % 12 + 1, 1) - dt.timedelta(1)).day
        for d in range(1, last + 1):
            day, x = D(m, d), x0 + (d - .5)*cw
            if day in classes: num += 1; g += C(x, y, 11.5, GOLD) + T(x, y + 6, classes[day], 16, INK, w=700)
            elif day in off: g += C(x, y, 5, 'none', RED, 2.2)
            elif day in sea:
                if day in (D(7, 25), D(8, 1)): g += R(x - cw/2, y - 11, 7*cw, 22, BLUE, r=5)
            elif not (m == 8 and d < 14): o += C(x, y, 2.6 if day.weekday() < 5 else 1.7, ink(.36))
        if g: o += key(g)
    o += key(T(x0 + 7.7*cw, y0 + 6*rh + 6, 'Seattle', 18, BLUE, 'start', w=700))
    assert num == 14
    return o + cap('Seven weeks, then two weeks in Seattle (provisional)'), 'Provisional calendar from February to August 2027: seven numbered weeks with 14 classes on Mondays and Wednesdays between 22 February and 21 April, no class on 1 March, on 5 April and in the mid-term week of 12 April, and the visit to Seattle from 25 July to 7 August.'
