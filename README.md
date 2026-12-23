# ds-tools-selfstudy

Self-study site for *Claim, Check, Ship: Tools for Trustworthy Data Science* (NSYSU MATH457 / MATH608, Spring 2027).

Pages are written in `content/*.md`; the HTML files in the root are generated. See `tools/AUTHORING.md`.

```bash
uv sync && (cd starter && uv sync --all-groups)
python3 tools/examples.py          # run every code example
uv run python tools/build.py       # build the pages
python3 tools/check.py && node tools/browser_check.js
```

`starter/` is the project students receive, `reference/` holds lab solutions, `data/` the snapshot script.
