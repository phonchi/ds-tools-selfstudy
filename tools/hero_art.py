#!/usr/bin/env python3
"""Draw the banner figure of each page into content/_hero/<page>.svg.

  cd starter && uv run python ../tools/hero_art.py [page ...]     (no page = all)

Every figure is computed: from starter/data, from a page's stored output, or from a
seeded simulation. `assert` ties the numbers shown to the numbers taught on the page.
Figures live in tools/hero/*.py: one function per page that returns (svg, description).
Rules: canvas 480 x 350, text at least 14, no ids, caption with cap(), one highlight colour.
"""
import importlib, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hero.kit import ROOT, reset, wrap

if __name__ == '__main__':
    FIG = {}
    for f in sorted((ROOT/'tools/hero').glob('[a-z]*.py')):
        if f.stem != 'kit': FIG.update({k: v for k, v in vars(importlib.import_module(f'hero.{f.stem}')).items() if getattr(v, 'page', None)})
    FIG = {v.page: v for v in FIG.values()}
    out = ROOT/'content/_hero'; out.mkdir(exist_ok=True)
    for p in sys.argv[1:] or FIG:
        reset(); (out/f'{p}.svg').write_text(wrap(*FIG[p]())); print('drew', p)
