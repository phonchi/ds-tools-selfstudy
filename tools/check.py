#!/usr/bin/env python3
"""Static checks: English only, links and anchors, unique ids, depth minimums.  python3 tools/check.py [page ...]"""
import html, json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
S = json.loads((ROOT/'tools/pages.json').read_text()); G = {p: g['title'] for g in S['groups'] for p in g['pages']}
MIN = {'Weekly chapters': (5500, 5, 14, 16, 6, 3, 20), 'Practice labs': (1800, 1, 5, 4, 3, 2, 0), 'Theory and reading': (4500, 4, 9, 12, 5, 2, 16),
       'Optional toolbox': (2500, 2, 7, 8, 3, 1, 12), 'Start here': (2500, 2, 7, 8, 3, 1, 12)}
SPECIAL = {'index': None, 'cheatsheet': None, 'setup': (2000, 0, 0, 6, 1, 0, 8), 'statistical_english': (2500, 1, 0, 10, 4, 1, 16),
           'agent_extensions': (2500, 1, 0, 8, 3, 1, 12), 'multi_agent': (2200, 2, 0, 8, 3, 1, 12), 'verification': (3500, 2, 3, 10, 3, 1, 16), 'finding_data': (2200, 0, 2, 8, 3, 1, 12), 'lab2': (1800, 1, 2, 4, 3, 2, 0)}
pages = sys.argv[1:] or [p for p in G if (ROOT/f'{p}.html').exists()]; bad = 0
ids = {p: set(re.findall(r'\bid="([^"]+)"', (ROOT/f'{p}.html').read_text())) for p in G if (ROOT/f'{p}.html').exists()}
for p in pages:
    h = (ROOT/f'{p}.html').read_text(); md = (ROOT/f'content/{p}.md').read_text(); E = []
    if m := re.search(r'[\u3000-\u9fff\uff00-\uffef]', h): E.append('CJK character: ' + h[max(0, m.start()-30):m.end()+20])
    body = re.sub(r'<(script|style|svg)\b.*?</\1>', '', h, flags=re.S); txt = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<pre.*?</pre>', '', body, flags=re.S)))
    for c, n in (('\u2014', 'em dash'), (':::', 'unparsed container'), ('TODO', 'TODO')):
        if c in txt: E.append(f'{n}: …{txt[max(0, txt.index(c)-40):txt.index(c)+30]!r}')
    if m := re.search(r'[\U0001F300-\U0001FAFF\u2600-\u27BF]', txt): E.append(f'emoji {m[0]}')
    a = re.findall(r'\bid="([^"]+)"', h); d = {x for x in a if a.count(x) > 1}
    if d: E.append(f'duplicate ids {sorted(d)[:6]}')
    if 'Math.random' in re.sub(r"if\(t\.dataset\.fc==='shuffle'\).*?;", '', h.replace('x=>[Math.random(),x]', '')): E.append('Math.random in a widget')
    for u in re.findall(r'<a href="([^"]+)"', body):
        if re.match(r'https?:|mailto:', u): continue
        f, _, i = html.unescape(u).partition('#'); q = f.removesuffix('.html') or p
        if f.endswith('.html') or not f:
            if q not in G: E.append(f'link to unknown page {u}')
            elif i and q in ids and i not in ids[q]: E.append(f'missing anchor {u}')
        elif not (ROOT/f).exists(): E.append(f'missing file {u}')
    need = SPECIAL.get(p, MIN.get(G[p])) if p in G else None
    got = (len(txt.split()), h.count('class="viz-panel"'), len(re.findall(r'^`{3,}(?:python|bash|lean)[ \t]+run', md, re.M)), h.count('class="quiz-box"'), h.count('class="exercise"'), len(re.findall(r'^:{3,}predict', md, re.M)), h.count('class="fc-card"'))
    if need: E += [f'depth: {n} {g} < {m}' for n, g, m in zip(('words', 'widgets', 'run blocks', 'quizzes', 'exercises', 'predict', 'cards'), got, need) if g < m]
    fb = [len(x.partition('::')[2].strip()) for x in re.findall(r'^- \[[ xX]\].*$', md, re.M)]
    sol = [len(x) for x in re.findall(r'---solution---\n(.*?)^:{3,}\s*$', md, re.M | re.S)]
    wid = [(ROOT/f'content/widgets/{n}.html').read_text() for n in re.findall(r'^:{3,}widget (\S+)', md, re.M)]
    if fb and sum(fb)/len(fb) < 60: E.append(f'shallow: quiz feedback averages {sum(fb)/len(fb):.0f} characters (60+); name the wrong step and the consequence')
    if sol and sum(sol)/len(sol) < 300: E.append(f'shallow: solutions average {sum(sol)/len(sol):.0f} characters (300+); show the working, a computed result and its interpretation')
    code = [sum(len(x) for x in re.findall(r'<script[^>]*>(.*?)</script>', w, re.S)) for w in wid]
    if wid and sum(code)/len(code) < 1250: E.append(f'shallow: widget scripts average {sum(code)/len(code):.0f} bytes (1250+, text does not count); a table whose highlighted row moves is not a mechanism')
    if wid and sum(bool(re.search(r'DS\.(svg|plot)', w)) for w in wid) < .6*len(wid): E.append('shallow: fewer than 60% of the widgets draw anything (DS.svg or DS.plot)')
    right = [re.findall(r'data-correct="(\w+)"', q).index('true') for q in re.findall(r'<div class="quiz-options">(.*?)<div class="quiz-feedback"', h, re.S)]
    mini = [m for m in re.findall(r'<p class="mini">(.*?)</p>', h, re.S) if len(m) > 40]
    if len(mini) != len(set(mini)): E.append('boilerplate: the same widget caption is used twice; say what THIS widget shows and what to try')
    if re.search(r'Use the labelled coordinates|Each labelled rectangle represents|predict which visual feature will change', h): E.append('boilerplate caption: write one specific sentence for each widget')
    if len(right) > 7 and max(right.count(i) for i in range(4)) > .5*len(right): E.append(f'correct answers are mostly in one position: {right}')
    print(('FAIL ' if E else 'ok   ') + p, *[f'\n     - {e}' for e in E], sep=''); bad += bool(E)
sys.exit(bool(bad))
