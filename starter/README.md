# bridge-lab

The project you carry through all seven weeks of *Claim, Check, Ship*.

```bash
uv sync                      # build the locked environment
uv run pytest -q             # is the snapshot intact?
uv run python labs/lab1_figure.py
```

| Folder | What goes there |
|---|---|
| `data/raw/` | The frozen snapshot. Never edit these files. |
| `data/clean/` | Anything your code produces. Safe to delete and rebuild. |
| `src/` | Functions used by more than one script |
| `labs/` | One script per lab |
| `tests/` | Checks that must keep passing |
| `figs/` | Saved figures |

Data: hourly bicycle counts on the Fremont Bridge, City of Seattle (public domain), and daily weather from Open-Meteo (CC BY 4.0), 2012-10-03 to 2026-11-30.
