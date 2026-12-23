# Rules for this project

- Answer in English. Keep explanations short.
- Run Python with `uv run python <file>`. Add packages with `uv add <package>`. Never use `pip install`.
- Never modify anything in `data/raw/`. Write derived files to `data/clean/`.
- Save figures to `figs/` with `savefig()`. Do not call `plt.show()`.
- After changing code, run `uv run pytest -q` and report the result as it is, including failures.
- Say how many rows you dropped, filled or changed, and why.
- Do not run `git commit` or `git push`. I do that after reading the diff.
