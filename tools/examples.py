#!/usr/bin/env python3
"""Run the ```python run / ```bash run blocks of content/<page>.md and store their real output.

  python3 tools/examples.py [--check] [page ...]

```lean run blocks are checked one file at a time (LEAN=path to lean, or ~/lean/.tools/elan).
Blocks of one page share one session in document order; `session=name` opens a separate one.
Flags after `run`:  fail (an exception / non-zero exit is expected and shown)   fig (inline SVG of the current figure)
                    hide (run, show nothing)                                    noout (show code, no output)
Each session starts in a scratch copy of starter/. Results go to content/_out/<page>.json, keyed by a
hash of all code so far in the session, so build.py can refuse stale output.
"""
import concurrent.futures as cf, hashlib, json, os, pathlib, re, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
FENCE = re.compile(r'^(`{3,})(python|bash|lean)[ \t]+run\b([^\n]*)\n(.*?)^\1[ \t]*$', re.M | re.S)

def blocks(md):
    state = {}
    for m in FENCE.finditer(md):
        lang, opts, code = m[2], m[3].split(), m[4]
        name = next((o[8:] for o in opts if o.startswith('session=')), 'main') + ':' + lang
        h = hashlib.sha256((state.get(name, '') + lang + ' '.join(sorted(opts)) + code).encode()).hexdigest()[:16]
        state[name] = h
        yield dict(lang=lang, opts=opts, code=code, session=name, key=h)

LEAN = os.environ.get('LEAN') or shutil.which('lean') or next(map(str, pathlib.Path.home().glob('lean/.tools/elan/toolchains/*/bin/lean')), '')

def run_lean(bl):
    res = {}
    for i, b in enumerate(bl):
        with tempfile.TemporaryDirectory() as t:
            f = pathlib.Path(t)/'Main.lean'; f.write_text(b['code'])
            p = subprocess.run([LEAN, str(f)], capture_output=True, text=True, timeout=120)
        out = re.sub(r'^\S*Main\.lean:(\d+):(\d+): ', r'line \1: ', p.stdout + p.stderr, flags=re.M)
        if bool(p.returncode) != ('fail' in b['opts']): raise SystemExit(f'lean block {i+1} exit {p.returncode}:\n{b["code"]}\n{out}')
        res[b['key']] = dict(out=out or 'No messages: Lean accepted the file.\n', err=None)
    return res

PY = r'''
import sys, json, io, contextlib, traceback, warnings, re, os
sys.path.insert(0, os.getcwd())
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"svg.hashsalt":"ds","svg.fonttype":"none","figure.figsize":(8,3.6),"font.family":"sans-serif",
 "font.sans-serif":["Noto Sans","DejaVu Sans"],"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.color":"#e8e2d6",
 "axes.axisbelow":True,"figure.facecolor":"none","axes.facecolor":"none","axes.edgecolor":"#8a8578","font.size":11,
 "axes.prop_cycle":plt.cycler(color=["#2c3e7a","#c0392b","#1a6b4a","#d68910","#8e44ad","#8a8578"])})
ns = {"__name__":"__main__"}; out = []
for i, b in enumerate(json.load(open(sys.argv[1]))):
    buf = io.StringIO(); err = None
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try: exec(compile(b["code"], f"<block {i+1}>", "exec"), ns)
        except BaseException as e:
            err = f"{type(e).__name__}: {e}"
    r = {"out": buf.getvalue(), "err": err}
    if "fig" in b["opts"] and not err:
        s = io.StringIO(); plt.savefig(s, format="svg", bbox_inches="tight", metadata={"Date":None}); 
        r["svg"] = s.getvalue()[s.getvalue().index("<svg"):]
    plt.close("all"); out.append(r)
    if err and "fail" not in b["opts"]:
        out[-1]["fatal"] = traceback.format_exc() + "\n" + err; break
json.dump(out, open(sys.argv[2], "w"))
'''

def run_session(name, bl):
    if name.endswith(':lean'): return run_lean(bl)
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); work = t / 'bridge-lab'
        shutil.copytree(ROOT / 'starter', work, ignore=shutil.ignore_patterns('.venv', '__pycache__', '.pytest_cache', '.hypothesis'))
        env = dict(os.environ, HOME=str(t), UV_PROJECT_ENVIRONMENT=str(ROOT/'starter/.venv'), UV_NO_SYNC='1', UV_OFFLINE='1', UV_CACHE_DIR=os.path.expanduser('~/.cache/uv'), VIRTUAL_ENV=str(ROOT/'starter/.venv'), PATH=f"{ROOT/'starter/.venv/bin'}:{os.environ['PATH']}",
                   PYTHONHASHSEED='0', NO_COLOR='1', TERM='dumb', LC_ALL='C.UTF-8', PAGER='cat', GIT_PAGER='cat', COLUMNS='88',
                   GIT_AUTHOR_NAME='Mei Lin', GIT_AUTHOR_EMAIL='mei@example.com', GIT_COMMITTER_NAME='Mei Lin', GIT_COMMITTER_EMAIL='mei@example.com',
                   GIT_AUTHOR_DATE='2027-02-24T10:00:00+0800', GIT_COMMITTER_DATE='2027-02-24T10:00:00+0800',
                   GIT_CONFIG_COUNT='2', GIT_CONFIG_KEY_0='init.defaultBranch', GIT_CONFIG_VALUE_0='main', GIT_CONFIG_KEY_1='advice.detachedHead', GIT_CONFIG_VALUE_1='false')
        if name.endswith(':python'):
            (t/'in.json').write_text(json.dumps(bl)); (t/'run.py').write_text(PY)
            p = subprocess.run([str(ROOT/'starter/.venv/bin/python'), str(t/'run.py'), str(t/'in.json'), str(t/'out.json')], cwd=work, env=env, capture_output=True, text=True, timeout=600)
            if not (t/'out.json').exists(): raise SystemExit(f'{name}: runner died\n{p.stderr[-3000:]}')
            res = json.loads((t/'out.json').read_text())
        else:
            script = ''
            for i, b in enumerate(bl):
                (t/f'b{i}.sh').write_text(b['code'])
                script += f'exec 3>&1 >"{t}/o{i}" 2>&1; . "{t}/b{i}.sh"; echo $? >"{t}/c{i}"; exec 1>&3 2>&3\n'
            subprocess.run(['bash', '-c', script], cwd=work, env=env, timeout=600, stdin=subprocess.DEVNULL)
            res = []
            for i, b in enumerate(bl):
                if not (t/f'c{i}').exists(): res.append(dict(out='', err=None, fatal=f'block {i+1} never finished')); break
                code = (t/f'c{i}').read_text().strip(); r = dict(out=(t/f'o{i}').read_text(errors='replace'), err=None)
                if code != '0' and 'fail' not in b['opts']: r['fatal'] = f'exit {code}\n{r["out"]}'
                res.append(r)
        for r in res:
            for k in ('out', 'err'):
                if r.get(k): r[k] = re.sub(r'/\S*?/tmp\.\w{10}', '/tmp/tmp.k3Vx8QpLzR', re.sub(r'(?<![\w/])/tmp/tmp\.\w{10}', '/tmp/tmp.k3Vx8QpLzR', r[k].replace(str(work), '~/bridge-lab').replace(str(t), '~')))
        bad = [r['fatal'] for r in res if r.get('fatal')]
        if bad: raise SystemExit(f'{name} block {len(res)}:\n{bl[len(res)-1]["code"]}\n{bad[0][-2500:]}')
        return {b['key']: r for b, r in zip(bl, res)}

def page(stem, check=False):
    bl = list(blocks((ROOT/f'content/{stem}.md').read_text())); dst = ROOT/f'content/_out/{stem}.json'
    old = json.loads(dst.read_text()) if dst.exists() else {}
    if not check and set(old) == {b['key'] for b in bl}: return f'{stem}: up to date'
    ses = {}
    for b in bl: ses.setdefault(b['session'], []).append(b)
    new = {}
    for k, v in ses.items(): new.update(run_session(k, v))
    if check:
        diff = [k for k in new if new[k].get('out') != old.get(k, {}).get('out')]
        return f'{stem}: {len(new)} blocks, ' + ('all outputs reproduced' if not diff else f'DIFFERENT {diff}')
    dst.parent.mkdir(exist_ok=True); dst.write_text(json.dumps(new, indent=1, ensure_ascii=False) + '\n')
    return f'{stem}: ran {len(new)} blocks'

if __name__ == '__main__':
    a = sys.argv[1:]; check = '--check' in a; a = [x for x in a if x != '--check'] or sorted(p.stem for p in (ROOT/'content').glob('*.md'))
    bad = 0
    with cf.ThreadPoolExecutor(4) as ex:
        for s, f in [(s, ex.submit(page, s, check)) for s in a]:
            try: m = f.result(); bad += 'DIFFERENT' in m
            except SystemExit as e: m = f'{s}: FAILED {e}'; bad += 1
            print(m)
    sys.exit(bool(bad))
