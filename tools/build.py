#!/usr/bin/env python3
"""content/*.md -> *.html.  uv run python tools/build.py [page ...]   (syntax: tools/AUTHORING.md)"""
import html, json, pathlib, re, sys
from markdown_it import MarkdownIt
from mdit_py_plugins.dollarmath import dollarmath_plugin
from pygments import lex
from pygments.lexers import get_lexer_by_name
from pygments.token import Token
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import examples

ROOT = pathlib.Path(__file__).resolve().parent.parent; T = ROOT/'tools'
SITE = json.loads((T/'pages.json').read_text()); PAGES = SITE['pages']; ORDER = [p for g in SITE['groups'] for p in g['pages']]
esc = lambda s: html.escape(s, quote=True)
CLS = [(Token.Comment,'com'),(Token.Literal.String,'str'),(Token.Literal.Number,'num'),(Token.Keyword,'kw'),(Token.Operator.Word,'kw'),(Token.Name.Function,'fn'),(Token.Name.Class,'fn'),(Token.Name.Builtin,'fn'),(Token.Name.Decorator,'fn')]
NAMES = dict(python='Python', bash='Terminal', sql='SQL', lean='Lean 4', toml='TOML', yaml='YAML', json='JSON', markdown='Markdown', prompt='Prompt', diff='Diff', powershell='PowerShell', smt='SMT-LIB', rust='Rust')

def hl(code, lang):
    if lang in ('prompt', 'text', 'smt'): return esc(code)
    if lang == 'diff':
        return '\n'.join(f'<span class="{"ins" if l[:1]=="+" else "del" if l[:1]=="-" else "com" if l[:2] in ("@@","di","in") else ""}">{esc(l)}</span>' for l in code.split('\n'))
    try: lx = get_lexer_by_name({'lean': 'lean4'}.get(lang, lang), stripnl=False, ensurenl=False)
    except Exception: return esc(code)
    r = ''
    for tok, v in lex(code, lx):
        c = next((c for t, c in CLS if tok in t), None)
        r += '\n'.join(f'<span class="{c}">{esc(x)}</span>' if c and x else esc(x) for x in v.split('\n'))
    return r

class Page:
    def __init__(s, stem):
        s.stem, s.meta = stem, PAGES[stem]; s.md = (ROOT/f'content/{stem}.md').read_text()
        f = ROOT/f'content/_out/{stem}.json'; s.out = json.loads(f.read_text()) if f.exists() else {}
        s.n = dict(q=0, w=0, t=0, x=0); s.toc = []; s.cards = []; s.keys = iter(list(examples.blocks(s.md))); s.ids = set()
        m = s.m = MarkdownIt('commonmark', {'html': True, 'typographer': True}).enable(['table', 'smartquotes']).use(dollarmath_plugin, allow_space=False, double_inline=True)
        r = m.renderer.rules
        r['math_inline'] = lambda t, i, *_: '$' + esc(t[i].content) + '$'
        r['math_inline_double'] = r['math_block'] = lambda t, i, *_: '<div class="math">$$' + esc(t[i].content.strip()) + '$$</div>'
        r['fence'] = lambda t, i, *_: s.fence(t[i].info.strip(), t[i].content)
        r['table_open'] = lambda *_: '<div class="x-scroll" tabindex="0"><table class="cmp-table">'; r['table_close'] = lambda *_: '</table></div>'
        r['link_open'] = s.link
    def link(s, t, i, *_):
        h = t[i].attrs['href']; return f'<a href="{esc(h)}"' + (' target="_blank" rel="noopener"' if h.startswith('http') else '') + '>'
    def fence(s, info, code):
        lang, *o = info.split() or ['text']; code = code.rstrip('\n'); res = None
        title = ' '.join(o).partition('title=')[2].strip('"') if 'title=' in info else ''
        if 'run' in o:
            b = next(s.keys); res = s.out.get(b['key'])
            if res is None: raise SystemExit(f'{s.stem}: stale output, run tools/examples.py {s.stem}\n{code[:200]}')
            if 'hide' in o: return ''
        if lang == 'text': return f'<pre class="term-out" tabindex="0">{esc(code)}</pre>'
        h = f'<figure class="code"><figcaption><span>{esc(title or NAMES.get(lang, lang))}</span><button type="button" class="copy">Copy</button></figcaption><pre tabindex="0"><code class="l-{lang}">{hl(code, lang)}</code></pre>'
        if res and 'noout' not in o:
            o_ = res['out'].rstrip('\n') + (('\n' if res['out'] else '') + res['err'] if res.get('err') else '')
            if o_: h += f'<div class="out{" err" if res.get("err") else ""}"><span class="out-tag">Output</span><pre tabindex="0">{esc(o_)}</pre></div>'
            if res.get('svg'): h += '<div class="figsvg">' + re.sub(r'(id="|url\(#|href="#)', lambda m: m[1] + f'{s.stem}-{b["key"][:5]}-', res['svg']) + '</div>'
        return h + '</figure>'
    def il(s, x): return s.m.renderInline(x.strip())
    def bl(s, x): return s.render(x)
    def render(s, md):
        """Split out ::: containers (nestable with more colons), render the rest as Markdown, in order."""
        L = md.split('\n'); r = ''; buf = []; i = 0; fence = None
        def flush():
            nonlocal r, buf
            if buf: r += s.m.render('\n'.join(buf)); buf = []
        while i < len(L):
            f = re.match(r'^(`{3,})', L[i])
            if f and (fence is None or L[i].strip() == fence): fence = None if fence else f[1]
            m = None if fence or f else re.match(r'^(:{3,})\s*([a-z]+)\s*(.*)$', L[i])
            if not m: buf.append(L[i]); i += 1; continue
            j = i + 1; inner = None
            while j < len(L):
                g = re.match(r'^(`{3,})', L[j])
                if g and (inner is None or L[j].strip() == inner): inner = None if inner else g[1]
                if not inner and L[j].strip() == m[1]: break
                j += 1
            else: raise SystemExit(f'{s.stem}: unclosed {L[i]}')
            flush(); r += getattr(s, 'c_' + m[2], s.box)(m[2], m[3].strip(), '\n'.join(L[i+1:j])); i = j + 1
        flush(); return r
    BOX = dict(note=('', 'Note'), key=('green', 'Key idea'), warn=('warm', 'Watch out'), seattle=('purple', 'Seattle link'), grad=('purple', 'Optional challenge'), check=('green', 'Check'), theorem=('thm', 'Theorem'), proof=('thm proof', 'Proof'), definition=('thm', 'Definition'))
    def box(s, k, a, b):
        if k not in s.BOX: raise SystemExit(f'{s.stem}: unknown block :::{k}')
        c, l = s.BOX[k]; return f'<div class="info-box {c}"><div class="info-label">{l}</div>' + (f'<p class="box-title">{s.il(a)}</p>' if a else '') + s.bl(b) + '</div>'
    def c_predict(s, k, a, b): return f'<details class="reveal"><summary><span class="rv-tag">Predict first</span>{s.il(a)}<span class="rv-hint">Commit to an answer, then open</span></summary><div class="rv-body">{s.bl(b)}</div></details>'
    def c_qa(s, k, a, b): return f'<details class="reveal qa"><summary><span class="rv-tag">Q&amp;A</span>{s.il(a)}</summary><div class="rv-body">{s.bl(b)}</div></details>'
    def c_deep(s, k, a, b): return f'<details class="reveal deep"><summary><span class="rv-tag">Go deeper</span>{s.il(a)}</summary><div class="rv-body">{s.bl(b)}</div></details>'
    def c_exercise(s, k, a, b):
        s.n['x'] += 1; q, _, sol = b.partition('\n---solution---\n')
        return f'<div class="exercise"><div class="ex-label">Exercise {s.n["x"]}</div><h4>{s.il(a)}</h4>{s.bl(q)}' + (f'<details class="sol"><summary>Show a solution</summary>{s.bl(sol)}</details>' if sol else '') + '</div>'
    def c_steps(s, k, a, b): return f'<div class="steps">{s.bl(b)}</div>'
    def c_tabs(s, k, a, b):
        s.n['t'] += 1; g = f't{s.n["t"]}'; P = re.split(r'^==\s*(.+)$', b, flags=re.M)[1:]
        bar = ''.join(f'<button type="button" role="tab" class="ct-btn{" active" if i==0 else ""}" aria-selected="{str(i==0).lower()}">{esc(n.strip())}</button>' for i, n in enumerate(P[::2]))
        return f'<div class="code-tabs" id="{g}"><div class="ct-bar" role="tablist">{bar}</div>' + ''.join(f'<div class="ct-panel{" active" if i==0 else ""}" role="tabpanel">{s.bl(x)}</div>' for i, x in enumerate(P[1::2])) + '</div>'
    def c_quiz(s, k, a, b):
        s.n['q'] += 1; q, *o = re.split(r'^- \[([ xX])\]\s*', b, flags=re.M); O = list(zip(o[::2], o[1::2]))
        if sum(c != ' ' for c, _ in O) != 1 or len(O) < 3: raise SystemExit(f'{s.stem}: quiz {s.n["q"]} needs 3+ options and exactly one [x]: {q[:80]}')
        h = f'<div class="quiz-box" id="quiz{s.n["q"]}"><div class="quiz-label">{esc(a or "Check yourself")}</div><div class="quiz-q">{s.bl(q)}</div><div class="quiz-options">'
        for i, (c, x) in enumerate(O):
            t, d, fb = x.partition('::')
            if not fb.strip(): raise SystemExit(f'{s.stem}: quiz {s.n["q"]} option {i+1} has no ":: feedback"')
            h += f'<button type="button" class="quiz-opt" data-correct="{str(c != " ").lower()}"><span class="opt-letter">{"ABCDEF"[i]}</span><span>{s.il(" ".join(t.split()))}</span></button><template>{s.il(" ".join(fb.split()))}</template>'
        return h + '</div><div class="quiz-feedback" aria-live="polite"></div></div>'
    def c_widget(s, k, a, b):
        s.n['w'] += 1; name, _, title = a.partition(' '); f = ROOT/f'content/widgets/{name}.html'
        return f'<div class="viz-panel" id="w-{name}"><div class="viz-head"><span class="viz-tag">Interactive</span><h4>{s.il(title)}</h4></div>{f.read_text()}<div class="viz-cap">{s.bl(b)}</div></div>'
    def c_cards(s, k, a, b):
        for l in filter(str.strip, b.split('\n')):
            x, d, y = l.lstrip('- ').partition(' :: ')
            if not d: raise SystemExit(f'{s.stem}: card without " :: " {l}')
            s.cards.append((x, y))
        return '<div class="fc-controls"><button type="button" data-fc="shuffle">Shuffle</button><button type="button" data-fc="all">Flip all</button><button type="button" data-fc="none">Reset</button></div><div class="fc-grid">' + ''.join(f'<button type="button" class="fc-card" aria-pressed="false"><span class="fc-inner"><span class="fc-face fc-front">{s.il(x)}<span class="fc-hint">click to flip</span></span><span class="fc-face fc-back" aria-hidden="true">{s.il(y)}</span></span></button>' for x, y in s.cards) + '</div>'
    def c_html(s, k, a, b):                                                     # {{thumb:page}} = miniature banner, {{tint:page}} = its colours
        b = re.sub(r'\{\{thumb:(\w+)\}\}', lambda m: (ROOT/f'content/_hero/thumb_{m[1]}.svg').read_text().replace('role="img"', 'aria-hidden="true"'), b)
        return re.sub(r'\{\{tint:(\w+)\}\}', lambda m: '--hero-a:{};--hero-b:{}'.format(*PAGES[m[1]]['tint']), b)
    TAG = dict(mon='Monday', wed='Wednesday', opt='Optional', ref='Reference')
    def build(s):
        parts = re.split(r'^## +(.+)$', s.md, flags=re.M); lead, body = parts[0], ''
        lead = re.sub(r'^# .+\n', '', lead.lstrip())
        for n, (h, c) in enumerate(zip(parts[1::2], parts[2::2]), 1):
            m = re.match(r'(.*?)\s*(?:\{#([\w-]+)(?:\s+(\w+))?\})?\s*$', h); t, i, tag = m[1], m[2] or f's{n}', m[3]
            if i in s.ids: raise SystemExit(f'{s.stem}: duplicate id {i}')
            s.ids.add(i); s.toc.append((i, t, tag))
            body += f'<section id="{i}" data-tag="{tag or ""}"><div class="section-number">{n:02d}{" / " + s.TAG[tag] if tag else ""}</div><h2>{s.il(t)}</h2>{s.render(c)}</section>'
        M = s.meta; idx = ORDER.index(s.stem); prev, nxt = (ORDER[idx-1] if idx else None), (ORDER[idx+1] if idx+1 < len(ORDER) else None)
        home = s.stem == 'index'
        menu = ''.join(f'<div><p>{esc(g["title"])}</p>' + ''.join(f'<a href="{p}.html"{" aria-current=page" if p == s.stem else ""}>{esc(PAGES[p]["title"])}</a>' for p in g['pages']) + '</div>' for g in SITE['groups'])
        top = f'<a class="skip" href="#main">Skip to content</a><header class="topbar"><a class="brand" href="index.html">Claim, Check, Ship</a><details class="menu"><summary>All pages</summary><div class="menu-panel">{menu}</div></details></header><div class="progress" aria-hidden="true"><i></i></div>'
        meta = ''.join(f'<span>{esc(x)}</span>' for x in M.get('facts', []))
        art = ROOT/f'content/_hero/{s.stem}.svg'; tint = M.get('tint', ['#2c3e7a', '#1a6b4a']); h1 = esc(M.get("question", M["title"]))
        if M.get('accent'):                                                     # the words of the title shown in indigo
            if h1.count(esc(M['accent'])) != 1: raise SystemExit(f'{s.stem}: accent must occur once in the title')
            h1 = h1.replace(esc(M['accent']), f'<em>{esc(M["accent"])}</em>')
        hero = f'<div class="hero{" home" if home else ""}{" has-art" if art.exists() else ""}" style="--hero-a:{tint[0]};--hero-b:{tint[1]}"><div class="hero-content"><div class="kicker">{esc(M["kicker"])}</div><h1>{h1}</h1><p class="subtitle">{esc(M["subtitle"])}</p>{"<div class=facts>" + meta + "</div>" if meta else ""}</div>{art.read_text() if art.exists() else ""}</div>'
        toc = '' if home else '<nav class="toc" aria-label="On this page"><div class="toc-title">On this page</div><ol>' + ''.join(f'<li><a href="#{i}">{s.il(t)}</a>{"<em class=tg-"+g+">"+s.TAG[g]+"</em>" if g else ""}</li>' for i, t, g in s.toc) + '</ol></nav>'
        side = '' if home else '<nav class="rail" aria-label="Sections">' + ''.join(f'<a href="#{i}"><b>{n:02d}</b><span>{s.il(t)}</span></a>' for n, (i, t, _) in enumerate(s.toc, 1)) + '</nav>'
        pager = '<nav class="pager" aria-label="Page order">' + ''.join(f'<a href="{p}.html" class="{c}"><small>{l}</small>{esc(PAGES[p]["title"])}</a>' for p, l, c in [(prev, 'Previous', 'pv'), (nxt, 'Next', 'nx')] if p) + '</nav>'
        doc = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(M["title"])} | Claim, Check, Ship</title><meta name="description" content="{esc(M["subtitle"])}">
<meta property="og:title" content="{esc(M["title"])}"><meta property="og:description" content="{esc(M["subtitle"])}"><meta property="og:type" content="website">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%232a3c78'/%3E%3Cpath d='M8 17l5 5L24 10' stroke='%23e2b55a' stroke-width='4' fill='none'/%3E%3C/svg%3E">
<script>MathJax={{tex:{{inlineMath:[['$','$']],displayMath:[['$$','$$']],processEscapes:true}},options:{{skipHtmlTags:['script','noscript','style','textarea','pre','code','template']}}}};</script>
<script async src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-mml-chtml.js"></script>
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Noto+Sans:ital,wght@0,400;0,500;0,700;1,400&family=Noto+Serif:wght@600;700;900&display=swap" rel="stylesheet">
<style>{(T/"style.css").read_text()}</style></head><body><script>{(T/"site.js").read_text()}</script>
{top}{hero}{side}<main class="container" id="main">{'<div class="study-guide">' + s.render(lead) + '</div>' if lead.strip() and not home else s.render(lead)}{toc}{body}{pager}</main>
<footer>{SITE["footer"]}</footer></body></html>
'''
        if re.search(r'(?<![\w$])\d*\.?\d+\s*TODO|\bTODO\b', doc): print(f'  warning: TODO in {s.stem}')
        (ROOT/f'{s.stem}.html').write_text(re.sub(r'[ \t]+\n', '\n', doc))
        words = len(re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style|svg|pre).*?</\1>', '', doc, flags=re.S)).split())
        print(f'{s.stem:22} {len(doc)//1024:4} KB  words {words:6}  quiz {s.n["q"]:3}  widgets {s.n["w"]:2}  run {doc.count("out-tag") + doc.count("figsvg") - 2:3}  exercises {s.n["x"]:2}  cards {len(s.cards):3}')

if __name__ == '__main__':
    for p in sys.argv[1:] or [p for p in ORDER if (ROOT/f'content/{p}.md').exists()]: Page(p).build()
