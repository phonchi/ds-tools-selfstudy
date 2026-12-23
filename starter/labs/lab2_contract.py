"""Lab 2: one contract for the script of each experiment.

Run from bridge-lab, after you have read the script you are about to run.

  On an experiment folder that has the Git tag `baseline`:
      uv run python labs/lab2_contract.py ../rain-a
  Or on a single script that you saved somewhere else:
      uv run python labs/lab2_contract.py --script drafts/brief_a.py

The second form copies this project without labs/ into a temporary
folder, puts the script there as labs/rain_experiment.py, and checks it in the same
way. The expected numbers come from your ledger, not from the script under test.
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from matplotlib.image import imread

DATES, MISSING, GAP = 5172, 30, -1227.3
SCRIPT = "labs/rain_experiment.py"
NOT_COUNTED = (".venv/", ".pytest_cache/", ".hypothesis/")
PROJECT = [".gitignore", "AGENTS.md", "README.md", "opencode.json", "pyproject.toml", "data/raw", "src", "tests"]


def git(folder, *words):
    """Run git in the folder and return the paths it lists. Stop if git reports an error."""
    done = subprocess.run(["git", *words], cwd=folder, capture_output=True, text=True)
    if done.returncode != 0:
        raise SystemExit(f"git {' '.join(words)} failed in {folder}: {done.stderr.strip()}")
    return [path for path in done.stdout.split("\0") if path]


def changes_since_baseline(folder):
    """Every path that differs from the tag `baseline`: changed, deleted, new or ignored."""
    tracked = git(folder, "diff", "--name-only", "-z", "baseline")  # sees committed changes too
    new = git(folder, "ls-files", "--others", "-z", "--exclude-standard")
    ignored = git(folder, "ls-files", "--others", "-z", "--ignored", "--exclude-standard")
    paths = set(tracked + new + ignored)
    return sorted(p for p in paths if not p.startswith(NOT_COUNTED) and "__pycache__" not in Path(p).parts)


def count_is_reported(text, count, label):
    """True if the whole number stands on a line that also contains the label."""
    for line in text.splitlines():
        numbers = re.findall(r"(?<![\d.,-])\d[\d,]*(?!\d|\.\d)", line)
        if re.search(label, line, re.I) and count in [int(n.replace(",", "")) for n in numbers]:
            return True
    return False


def gap_is_reported(text):
    """True for -1227.3, or for 1227.3 on a line that says wet days have fewer, lower or less."""
    for line in text.splitlines():
        wet_is_less = re.search(r"\b(fewer|lower|less)\b", line, re.I) and not re.search(r"\bdry\b.*\bwet\b", line, re.I)
        for number in re.findall(r"-?\d[\d,]*\.\d+(?:e[+-]?\d+)?", line, re.I):
            value = float(number.replace(",", ""))
            if abs(value - GAP) < 0.05:
                return True
            if abs(value + GAP) < 0.05 and wet_is_less:
                return True
    return False


def png_times(folder):
    """The figures in figs/ and the time each was last written."""
    return {p.relative_to(folder).as_posix(): p.stat().st_mtime_ns for p in folder.glob("figs/**/*.png")}


def opens_as_image(path):
    try:
        return imread(path).size > 0
    except Exception:
        return False


def check(folder):
    folder = Path(folder).resolve()
    before = png_times(folder)
    run = subprocess.run([sys.executable, SCRIPT], cwd=folder, capture_output=True, text=True, timeout=300)
    changed = changes_since_baseline(folder)
    figures = [p for p, time in png_times(folder).items()  # written by this run, not left over
               if before.get(p) != time and opens_as_image(folder / p)]
    unexpected = [p for p in changed if p != SCRIPT and p not in figures]

    print("--- what the script printed ---")
    print(run.stdout.rstrip() or "(nothing)")
    if run.returncode != 0:
        print("error:", (run.stderr.strip().splitlines() or ["(no message)"])[-1])
    print("--- paths that differ from the baseline ---")
    print("\n".join(changed) or "(none)")

    checks = [
        ("the script runs without an error", run.returncode == 0),
        (f"it prints the number of dates, {DATES}", count_is_reported(run.stdout, DATES, "date|day|daily|row")),
        (f"it prints the missing hours, {MISSING}", count_is_reported(run.stdout, MISSING, "missing|null|absent|blank|nan")),
        (f"it prints wet minus dry as {GAP}, or as 1227.3 fewer", gap_is_reported(run.stdout)),
        ("it saves exactly one figure in figs/", len(figures) == 1),
        ("nothing else was changed, deleted or added: " + (", ".join(unexpected) or "nothing"), not unexpected),
    ]
    print("--- contract ---")
    for name, passed in checks:
        print("pass" if passed else "FAIL", " ", name)
    print("A pass on a number means that it appears in the output. Whether it was")
    print("computed from the table is shown only by the code.")
    return all(passed for _, passed in checks)


def check_script(script):
    """Check one script in a temporary copy of this project that has a fresh baseline."""
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp) / "project"
        for name in PROJECT:
            source, target = Path(name), folder / name
            target.parent.mkdir(parents=True, exist_ok=True)
            if source.is_dir():
                shutil.copytree(source, target, ignore=shutil.ignore_patterns("__pycache__"))
            else:
                shutil.copy(source, target)
        for name in ("labs", "figs"):
            (folder / name).mkdir()
        (folder / SCRIPT).write_text("# Rain and cycling. Run from the project root.\n")
        (folder / "figs" / ".gitkeep").write_text("")
        git(folder, "init", "-q")
        git(folder, "add", "-A")
        git(folder, "-c", "user.name=contract", "-c", "user.email=contract@example.org",
            "commit", "-q", "-m", "baseline")
        git(folder, "tag", "baseline")
        shutil.copy(script, folder / SCRIPT)
        return check(folder)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--script":
        ok = check_script(sys.argv[2])
    elif len(sys.argv) == 2:
        ok = check(sys.argv[1])
    else:
        raise SystemExit(__doc__)
    raise SystemExit(0 if ok else 1)
