# Week 1

### What you will be able to do

Move around a project in the shell, answer small questions about a data file without opening it, record your work as Git commits you can explain, and hand over a project that another person can rebuild from an empty folder.

**If you have thirty minutes after the lectures**, reread [the three places of Git](#git), [reading changes](#diff) and [the README](#readme). The sections marked *Optional* go beyond the lecture.

Keep your own `bridge-lab` folder open and type the commands. Reading about the shell teaches about as much as reading about swimming. The Terminal examples follow one another in a single shell session, so start from the project folder and keep the window open. The Python examples share one Python session.

**If the shell, Bash, Git or a diff is new to you**, read [First steps](first_steps.html) before or after the lecture. It explains each of them slowly, with the save file of a small game. This chapter uses the same commands on a real project.

You need the course project on your computer. If you do not have it yet, start with [Set up your computer](setup.html).

### What you still learn when an AI can do it

| Be able to do it yourself | Be able to read it | Give it to an AI |
|---|---|---|
| read a diff line by line | the markers of a conflict | options that you use once a year |
| commit, and say *why* | the lock file of the libraries | a first draft of the README |
| rerun the work in an empty folder | a longer shell command | the `.gitignore` file |

An AI can write *what* changed. *Why* it changed, and whether you accept it, is your part.

## A figure that nobody can rebuild {#problem mon}

A classmate sends you a figure. It shows that the Fremont Bridge in Seattle carries far more bicycles at 08:00 on weekdays than at weekends. You like it, and you want to check one detail, so you ask for the code. You receive a file called `final_v3_REAL.py`. You run it:

```text
FileNotFoundError: [Errno 2] No such file or directory: 'C:/Users/mei/Desktop/bike/data (2).csv'
```

You fix the path. Now a function is missing, because your version of a library is newer. You fix that too. The figure appears, but the bar at 08:00 is lower than in the picture you were sent. Which one is right? Your classmate no longer remembers which version of the script made the picture.

Nothing here is dishonest and nothing is difficult. The claim may well be true. The trouble is that **nobody can check it**, not even its author.

:::key A result is reproducible when a stranger can rebuild it
A **stranger** is someone who has your repository and nothing else: no access to your laptop, no memory of what you did, no chance to ask you a question. In three months, the stranger will usually be you.
:::

Scientists use two related words, and it helps to keep them apart. A result is **reproducible** if the same data and the same code give the same answer. It is **replicable** if a new study, with new data, reaches a consistent answer. Reproducible does not mean correct: a wrong calculation can be repeated perfectly. But a result that cannot be reproduced cannot even be examined, so it is the first thing to secure.

This course uses one loop every week.

| Step | Question | This week |
|---|---|---|
| **Claim** | What exactly am I saying? Could it be false? | "Anyone can rebuild Figure 1 with one command." |
| **Check** | What is the cheapest test that could prove me wrong? | Clone it into an empty folder and follow the README. |
| **Ship** | Can the evidence be found and rerun later? | A commit that contains the code, the lock file and a README. |

To make the claim true you need to control four things. The rest of this chapter takes them in turn.

| What can differ | Typical symptom | Tool |
|---|---|---|
| Where files are | `FileNotFoundError` | relative paths, the shell |
| Which version of the code | "It worked yesterday" | Git |
| Which versions of the libraries | A missing function, a changed default | uv and its lock file |
| Which random numbers, which order | Slightly different numbers each time | seeds and explicit sorting |

:::widget w1-stranger Can a stranger rebuild your figure?
Tick the ingredients one at a time and watch how far the stranger gets. Notice that a missing lock file does not stop them. It leaves a doubt that nobody sees, which can be worse than an error.
:::

:::quiz
You rerun your own script on the same computer and get exactly the same number. What have you shown?
- [ ] The number is correct. :: A script with a wrong formula also returns the same number every time. Repetition says nothing about correctness.
- [ ] A stranger can reproduce the number. :: Your computer still has your files, your paths and your installed libraries. The stranger has none of them.
- [x] On this computer, in its present state, the script gives a stable answer. :: That is a useful first check, and it is all this check can show. The stranger test needs a different computer or at least an empty folder.
- [ ] The result is replicable. :: Replication means new data and a consistent finding. You used the same data.
:::

## The shell: saying where you are {#shell mon}

A classmate sends you the command that draws the figure. You type exactly the same command and get `No such file or directory`. How can the same line work on one computer and fail on another?

A **shell** is a program that reads a line of text, runs the command in it, and shows the result. **Bash** is the shell used in this course. The window it runs in is called a **terminal**. It is like the command console of a game: you type a line instead of using the menus, and what you can write down you can repeat and share. A **script** is a file with such lines, a small mod of your own. Unlike a game, the shell works on your real files.

Why learn it, when you have a mouse? Because a command can be written down. "Click on the third folder" cannot go into a README; `cd data/raw` can. Coding agents, which you will meet next week, also work by writing shell commands, and you cannot supervise a language you cannot read.

The first idea is the **current folder**. At every moment, the shell is *in* one folder, and names you type are looked up from there.

```bash run title="Where am I, and what is here?"
pwd
ls
```

`pwd` means *print working directory*. The sign `~` is short for your home folder. `ls` lists what is inside. Add options, which begin with a dash, to change how a command behaves:

```bash run
ls -l data/raw
```

The number before the date is the size in bytes. The CSV file with hourly counts has about 3.2 million bytes. Now move:

```bash run
cd data/raw
pwd
ls
cd ../..
pwd
```

`cd` changes the current folder. The name `..` means *the folder above*, so `../..` goes up twice. The name `.` means *this folder*.

### Absolute and relative paths

A **path** is the address of a file. There are two kinds:

- An **absolute path** starts at the top of the disk: `/home/mei/bridge-lab/data/raw/fremont_hourly.csv`, or `C:\Users\mei\...` on Windows. It means the same thing wherever you are, but only on *your* computer.
- A **relative path** starts from the current folder: `data/raw/fremont_hourly.csv`. It works on every computer, as long as you start in the same place.

For shared work, the rule is simple. **Use paths relative to the project folder, and always run commands from the project folder.**

:::widget w1-paths Walk along a path
Choose where you are and what you type. The shell follows the path one name at a time. Try the same path from two different folders.
:::

A relative path has a hidden assumption: the place you start from. Here is the course's own figure script, run from the project folder and then from inside `labs/`.

```bash run
uv run python labs/lab1_figure.py
```

```bash run fail
cd labs
uv run python lab1_figure.py 2>&1 | tail -n 1
cd ..
```

`2>&1 | tail -n 1` only shortens the output: it keeps the last line of a long error message, which is the line to read first.

The same script and the same computer give a success and a failure. In the second run, the script asked to save `figs/lab1.png`, the shell was in `labs/`, and there is no folder `labs/figs`. This is why a README should say *where* to stand as well as *what* to type.

:::warn Reading a path error
Before you change the code, run `pwd` and `ls`. In most cases the file is where it should be and *you* are not.
:::

:::quiz
You are in `bridge-lab/labs`. Which command shows the first lines of the hourly data?
- [ ] `head data/raw/fremont_hourly.csv` :: This looks for `bridge-lab/labs/data/raw/...`. There is no `data` folder inside `labs`.
- [ ] `head /data/raw/fremont_hourly.csv` :: A path that starts with `/` begins at the top of the disk, not at the project.
- [x] `head ../data/raw/fremont_hourly.csv` :: `..` goes up to `bridge-lab`, and from there `data/raw/...` exists.
- [ ] `head ../../data/raw/fremont_hourly.csv` :: Two steps up leaves the project. You then look for a `data` folder beside `bridge-lab`.
:::

:::quiz
Which line is safest in a script that you will share?
- [ ] `pd.read_csv("C:/Users/mei/bridge-lab/data/raw/weather_daily.csv")` :: An absolute path works only for a user called mei on Windows.
- [ ] `pd.read_csv("weather_daily.csv")` :: This works only if the reader starts Python inside `data/raw`, which nobody will guess.
- [ ] `pd.read_csv("~/Desktop/weather_daily.csv")` :: `~` is your home folder. The stranger's Desktop does not contain your file.
- [x] `pd.read_csv("data/raw/weather_daily.csv")` :: It is relative to the project folder, and the file travels with the repository.
:::

## Questions to a file, without opening it {#pipes opt}

The hourly file has more than a hundred thousand rows. A spreadsheet will open it slowly, and may quietly change dates on the way. The shell can answer simple questions at once and never alters the file.

```bash run
wc -l data/raw/*.csv
head -n 4 data/raw/fremont_hourly.csv
tail -n 2 data/raw/fremont_hourly.csv
```

`wc -l` counts lines, including the header. `head` and `tail` show the beginning and the end. The `*` matches any text, so `data/raw/*.csv` means every CSV file in that folder.

`grep` keeps the lines that contain a pattern. In this file a missing count is an empty field, so a missing row ends in three commas.

```bash run
grep -c ',,,$' data/raw/fremont_hourly.csv
grep ',,,$' data/raw/fremont_hourly.csv | head -n 6
```

The option `-c` counts matching lines, and `$` means *end of line*. There are 30 hours with no count. Look at 2013-03-10 02:00 and 2014-03-09 02:00. Both are on the second Sunday in March, when clocks in Seattle jump from 02:00 to 03:00. That hour never existed. The gaps in June 2013 are different: the hour existed, and the record is missing. Two rows that look the same can have different causes, a theme that returns in [week 3](week3.html).

### Pipes

The vertical bar `|` is called a **pipe**. It sends the output of one command into the next one. Each command does one small job, and you build an answer from left to right. What is the largest number of bicycles in one hour?

```bash run
tail -n +2 data/raw/fremont_hourly.csv | cut -d, -f2 | sort | tail -n 1
```

Read it aloud: skip the header, keep the second field, sort, take the last line. The answer looks like a sensible number of bicycles. It is wrong.

:::predict The command ran without an error and gave a plausible number. Where is the mistake?
`sort` compares **text**, character by character. As text, `998` comes after `1097`, because the character `9` comes after `1`. The option `-n` asks for numerical order:

```bash run
tail -n +2 data/raw/fremont_hourly.csv | cut -d, -f2 | sort -n | tail -n 1
```

Nothing warned you. The first answer was a real value from the file, in a believable range, and still not the maximum.
:::

:::widget w1-pipe The same pipe, with text order and with number order
Step through the pipe, then switch the sort mode. The yellow cell is the true maximum. Small invented numbers are used so that all rows fit.
:::

This is your first example of the pattern this course is built on: **a result that looks right and is not**. The defence is a second, independent way to reach the same number. For a maximum, that is cheap:

```python run
from src.bridge import load_hourly
d = load_hourly()
print(d["total"].max())
print(d.loc[d["total"].idxmax()])
```

Two tools with different weaknesses now agree. That is evidence, though not proof: both read the same file, so a mistake *in the file* would fool both.

You can save output to a file with `>`. Be careful: `>` replaces the file without asking, while `>>` adds to the end.

```bash run
mkdir -p data/clean
grep '^2026-11-1[3-7]' data/raw/fremont_hourly.csv > data/clean/november_gap.csv
wc -l data/clean/november_gap.csv
grep -c ',0,0,0$' data/clean/november_gap.csv
```

The pattern `[3-7]` matches one digit from 3 to 7. All 120 hours from 13 to 17 November 2026 are zero. Did nobody cycle across a busy bridge for five days? A stopped sensor is a more likely explanation, but this file does not say so. Write down the doubt and keep going.

:::quiz
The file `counts.csv` has no header and a whole number in the second field of every one of its 500 lines. What does `cut -d, -f2 counts.csv | sort -n | head -n 3` print?
- [ ] The first three rows of the file. :: The rows are reordered by `sort` before `head` sees them, and only field 2 is left.
- [x] The three smallest values in the second column. :: `sort -n` puts numbers in increasing order and `head` keeps the first three. On our own hourly file, the header and the empty counts would come first, so you would have to remove them.
- [ ] The three largest values in the second column. :: That needs `tail -n 3`, or `sort -nr`.
- [ ] The third column. :: `-f2` chooses the second field. The 3 belongs to `head`.
:::

:::quiz
You type `sort -n results.txt > results.txt` to sort a file in place. What happens?
- [ ] The file is sorted. :: The shell prepares the output file first, before `sort` has read anything.
- [ ] Bash refuses, because input and output are the same. :: Bash does not check this for you.
- [x] The file becomes empty. :: `>` empties the file before `sort` starts, so `sort` reads nothing. Write to a new name, then rename it.
- [ ] The sorted lines are added at the end. :: That would need `>>`, and it would also be a poor idea.
:::

:::exercise Dry days, counted twice
In `data/raw/weather_daily.csv`, the fourth field is precipitation in millimetres: rain plus melted snow. Without Python, find how many days had exactly `0.0` mm. Then check your answer with a second method.
---solution---
```bash run
cut -d, -f4 data/raw/weather_daily.csv | grep -c '^0.0$'
awk -F, '$4 == 0 {n++} END {print n}' data/raw/weather_daily.csv
```
`awk` splits each line into fields and compares numbers. Without the signs `^` and `$`, `grep` would also count values such as `10.0`, because they contain `0.0`. In a pattern the dot matches *any* character, so a careful version is `'^0\.0$'`. The two counts agree here.
:::

:::exercise In which years were the busiest hours?
Build a pipe that counts, for each year, the hours with more than 900 bicycles. You need one new command: `uniq -c` replaces each run of equal neighbouring lines by one line with a count.
---solution---
```bash run
awk -F, 'NR > 1 && $2 > 900' data/raw/fremont_hourly.csv | cut -c 1-4 | sort | uniq -c
```
`NR > 1` skips the header, and `cut -c 1-4` keeps the first four characters, the year. `uniq` only compares *neighbours*, so the input must be sorted first. Here the file is already in time order, but a pipe should not depend on luck. Years with no such hour are absent from the output. They are not listed as 0, which is easy to overlook.
:::

## Git: three places for every file {#git wed}

It is 11 pm, and the script that worked this afternoon does not work any more. You changed something in several places and do not remember where. You need the version from this afternoon.

You have probably saved copies such as `report2.docx` and `report_final.docx`. Copies answer "what did the file look like?" but not "what changed, when, and why?". **Git** records **commits**: snapshots of the whole project, each with an author, a time and a message.

A commit is like a save point in a game: you can continue from it, and you can return to it. Two things are different. Git **never saves by itself**, and a new save does not replace the old ones.

The part that confuses beginners is that Git keeps your files in three places.

1. The **working folder** is what you see in your editor.
2. The **staging area** is a draft of the next commit. You choose what goes in, as you pack a box before you close it. Games have no such step, so look at it twice.
3. The **repository** is the permanent history, stored in a hidden folder called `.git`.

:::widget w1-areas One file, three places
Press Next and watch where each version lives. The last two steps show why a commit can contain something other than what is on your screen.
:::

Now for real, in a **practice folder**. Your own `bridge-lab` already has a history and a GitHub remote from the setup page, and these experiments should not end up there. Copy the project files, without the hidden `.git` folder, into a new folder beside it. `mkdir` makes a folder, `cp -r` copies files and whole folders, a `\` at the end of a line means that the command continues on the next line, and `>` writes the output of a command into a file:

```bash run
mkdir ../git-practice
cp -r AGENTS.md README.md opencode.json pyproject.toml uv.lock .gitignore .gitattributes \
      data figs labs src tests ../git-practice
cd ../git-practice
mkdir -p data/clean
head -n 5 data/raw/weather_daily.csv > data/clean/sample.csv
```

All Git examples on this page from here on run in `git-practice`. A new repository starts with `git init`:

```bash run
git init -b main
git status --short
```

Two question marks mean *untracked*: Git sees the file and is not recording it. Put everything into the draft, look, then commit.

```bash run
git add .
git status --short | head -n 5
git commit -q -m "Start from the course project"
git log --oneline
```

`A` means *added to the draft*. The code in front of the message is the start of the commit's **hash**, a long identifier computed from its content and history. Two commits with the same hash have the same content, which is why a hash is a precise way to say "this version".

Where is `data/clean/sample.csv`, which we created a moment ago? It is not listed, because the file `.gitignore` tells Git to leave that folder alone. Derived files can be rebuilt by code, so the code is what we keep.

:::note Your name in the history
Git asks who you are the first time. Run `git config --global user.name "Your Name"` and `git config --global user.email "you@example.com"` once per computer. The name and address become a permanent part of every commit and are public in a public repository. GitHub can give you a private [no-reply address](https://docs.github.com/en/account-and-profile/setting-up-and-managing-your-personal-account-on-github/managing-email-preferences/setting-your-commit-email-address) for this.
:::

:::quiz
You edited `lab1.py`, ran `git add lab1.py`, then edited it again and ran `git commit`. What does the commit contain?
- [ ] Both edits. :: The second edit was never staged. It is still only in your working folder.
- [x] Only the first edit. :: A commit stores the staging area, which received a copy when you ran `git add`.
- [ ] Only the second edit. :: Git does not look at the working folder when it commits.
- [ ] Nothing, because the file changed after staging. :: Git does not object. `git status` lists the file twice, once as staged and once as modified. In `git status --short` it is one line, `MM lab1.py`.
:::

:::quiz
Why does Git have a staging area at all?
- [ ] It is a backup in case the commit fails. :: It is a draft that you prepare on purpose, not a safety copy.
- [ ] It makes commits faster. :: Speed is not the reason.
- [ ] It uploads files to GitHub. :: Nothing leaves your computer until you run `git push`.
- [x] It lets you commit some changes and leave others for later. :: You can fix a bug and try an idea in the same hour, then record them as two separate commits that each make sense.
:::

## Reading changes before you keep them {#diff wed}

You asked somebody to improve the title of a figure. The new title looks good. In the same change, Saturday has become a weekday, and nobody told you. You will find it only if you can read what changed.

A **diff** shows the difference between two versions, line by line. It is the most important thing in this chapter, because from next week on most changes to your files may come from an agent. If you can read a diff, you can stay responsible for the result.

Suppose we want the figure for 2019 rather than 2025.

```bash run
perl -pi -e 's/YEAR = 2025/YEAR = 2019/' labs/lab1_figure.py
git diff
```

`perl -pi -e` replaced one piece of text in the file. You can make the same change in your editor. In the diff:

- the lines with `---` and `+++` name the old and the new file;
- the line with `@@` gives the position in the file;
- a line starting with `-` was removed, and a line starting with `+` was added;
- all other lines are unchanged and shown for context.

A *changed* line always appears as one removal and one addition. Read every line that starts with `+` or `-`, and ask one question of each: **did I mean to do this?**

```bash run
git add labs/lab1_figure.py
git diff
git diff --staged --stat
```

After staging, plain `git diff` prints nothing, because the working folder and the draft agree. `git diff --staged` compares the draft with the last commit. Check it before each commit.

```bash run
git commit -q -m "Show 2019, the last full year before the pandemic"
git log --oneline
```

A good message says **why**. The diff already says what. "Update file" helps nobody, while "Show 2019, the last full year before the pandemic" can be questioned, and that is useful.

:::exercise Read a diff that does more than it says
A partner sends a change with the message "Tidy the axis label". Read it. Would you accept it?

```diff
@@ -15,3 +15,3 @@ d = d[d["timestamp"].dt.year == YEAR]
-weekend = d["timestamp"].dt.day_of_week >= 5
+weekend = d["timestamp"].dt.day_of_week > 5
 profile = d.groupby([weekend, d["timestamp"].dt.hour])["total"].mean().unstack(0)
 profile.columns = ["weekday", "weekend"]
@@ -20 +20 @@
-ax.set(xlabel="hour of day", ylabel="mean bicycles per hour")
+ax.set(xlabel="Hour of day", ylabel="Mean bicycles per hour")
```
---solution---
No. The label change is fine, but the first change is not about labels. In pandas, Monday is 0 and Sunday is 6. `>= 5` means Saturday and Sunday. `> 5` means Sunday only, so Saturday moves into the weekday group. The figure still looks reasonable, but every weekday value moves. By how much at 08:00?

```python run
from src.bridge import load_hourly
d = load_hourly()
y = d[d["timestamp"].dt.year == 2019]
w, h = y["timestamp"].dt.day_of_week, y["timestamp"].dt.hour
print("weekday 08:00, correct :", round(y[(w < 5) & (h == 8)]["total"].mean(), 1))
print("weekday 08:00, changed :", round(y[(w <= 5) & (h == 8)]["total"].mean(), 1))
```
One character moved the weekday value at 08:00 by about 78 counts per hour. The message did not mention it, and only the diff shows it.
:::

:::quiz
A diff contains these two lines: `-    d = d.dropna()` and `+    d = d.fillna(0)`. What changed?
- [ ] A line was added and nothing was removed. :: The line with `-` was removed. Together they replace one line with another.
- [ ] Only the speed of the program. :: The two functions do different things to the data.
- [x] Rows with a missing value used to be removed, and missing values are now treated as zero. :: Hours with no record now count as hours with no bicycles, so averages can change. Such a change needs a reason in the commit message.
- [ ] Nothing important, since both lines handle missing values. :: They handle them in opposite ways. One leaves the hour out, and the other claims that nobody came.
:::

## Environments: the same libraries everywhere {#uv wed}

You send your project to a friend. The code is the same, the data are the same, and the program stops with `AttributeError`, or worse, prints a slightly different number. Your friend installed the same library a year later than you did.

Your code stands on other people's code. `pandas`, `numpy` and the rest are released many times a year, and a new version can rename a function or change a default. "I used pandas" is therefore not a complete description of your work.

An old save of a game may not load after an update, or with other add-ons installed. A project has the same problem, so we write down the exact versions.

**uv** is a program that manages Python versions and libraries for one project. It uses two files and one folder:

| Item | Who writes it | What it says | Commit it? |
|---|---|---|---|
| `pyproject.toml` | you | "This project needs pandas and scikit-learn." | yes |
| `uv.lock` | uv | The chosen version and checksum of every package, including packages needed by your packages, for each supported Python version | yes |
| `.venv/` | uv | The installed files, for this computer | no |

Look at both levels for one library. We only wrote the name:

```bash run
grep -n 'dependencies' pyproject.toml
grep -A 2 '^name = "pandas"$' uv.lock
grep -c '^name = ' uv.lock
```

We asked for thirteen packages by name. The lock file fixes the version of every package that was needed to satisfy them, many more than we asked for. A package you have never heard of can change your result, and the lock file covers it too.

One detail matters when two people compare numbers. A lock file may hold *different* versions for different versions of Python:

```bash run
grep -A 5 '^name = "numpy"$' uv.lock | grep -E 'version|python'
```

So write down your Python version as well. `uv run python --version` prints it.

:::widget w1-lock What does a stranger get, months later?
Move the slider. The packages and versions are invented. Compare three ways of describing an environment: only names, ranges such as "same first digit", and a lock file.
:::

You need three commands:

```bash
uv sync --locked   # build .venv from uv.lock; stop if the lock file is out of date
uv add seaborn     # add a library, update both files, install it
uv run python labs/lab1_figure.py   # run inside the project's environment
```

`uv run` first makes sure that the packages in the lock file are present, then runs the command there. You never need to "activate" anything. Without `--locked`, `uv sync` may *update* an outdated lock file, which is convenient while you work and wrong when you test someone's published project. `uv run` also leaves extra packages in place, so a library you forgot to declare can go unnoticed until someone starts from an empty folder. The [uv documentation](https://docs.astral.sh/uv/concepts/projects/) describes the details.

```bash run
uv run python -c "import sys, pandas; print(sys.version.split()[0]); print('pandas', pandas.__version__)"
```

:::warn Why not `pip install`?
`pip install seaborn` changes the libraries on your computer and records nothing in the project. Your script works, you commit it, and the stranger gets `ModuleNotFoundError`. This is the most common way for a project to fail the stranger test. Use `uv add`, which writes down what it did.
:::

:::quiz
Your project works. You have `pyproject.toml` with `"pandas"` and no lock file. A friend installs it next year. What is the most accurate prediction?
- [ ] It will fail, because old packages disappear. :: Old releases normally stay available. The problem is that your friend will not ask for them.
- [ ] It will behave exactly the same, because the name is the same. :: The name says nothing about the version.
- [x] It will probably select newer versions than yours. :: The installation may work or fail, and the result may be identical, slightly different or broken. Your friend has no record to compare with.
- [ ] uv will search for the version you used. :: Nothing in the project records which version that was.
:::

:::quiz
Which of these belongs in the repository?
- [ ] `.venv/`, so that nobody has to install anything :: It is large and built for your operating system. On another computer it does not work.
- [x] `uv.lock` :: It is a text file, and it lets anyone with the same Python version and a supported system rebuild `.venv/` with the versions you used.
- [ ] A screenshot of the output of `pip list` :: A person can read it, but no program can install from it.
- [ ] Nothing. The README can say "needs a recent pandas" :: "Recent" has a different meaning every month.
:::

## Undoing things without fear {#undo wed}

People avoid Git because they are afraid of losing work. In fact, once something is committed it is hard to lose. What you need to know is which command touches which place.

| Situation | Command | What it changes |
|---|---|---|
| I broke a file and want the staged version back (the last commit, if nothing is staged) | `git restore file` | working folder; **unstaged edits are gone, even if you saved them** |
| I staged something by mistake | `git restore --staged file` | staging area only |
| I want to see how a file looked before | `git show HEAD~1:labs/lab1_figure.py` | nothing |
| A commit was wrong and others may have it | `git revert <hash>` | adds a new commit that does the opposite |
| Only the message of my last, unshared commit is wrong | `git commit --amend --only` | replaces the last commit |

`HEAD` means *the commit you are on*, and `HEAD~1` means *one before it*. Let us break the figure script and rescue it.

```bash run
echo 'this is not Python' >> labs/lab1_figure.py
git status --short
git restore labs/lab1_figure.py
git status --short
tail -n 1 labs/lab1_figure.py
```

Now undo the change of year, but keep the history honest:

```bash run
git revert --no-edit HEAD
git log --oneline
grep '^YEAR' labs/lab1_figure.py
```

The log has three commits. The mistake and its correction are both visible. For research that is better than pretending the mistake never happened, because someone may already have used the earlier version.

:::warn Two commands that can destroy work
`git restore file` and `git reset --hard` discard edits that were never committed, and Git cannot bring them back. Before either of them, run `git status`. When in doubt, commit first: an ugly commit is easier to repair than a lost afternoon.
:::

:::quiz
You pushed a commit with a wrong calculation yesterday, and a partner has already pulled it. How should you correct it?
- [ ] `git reset --hard HEAD~1`, then force the push :: This rewrites history that your partner already has. Their next pull becomes confusing, and the wrong version returns easily.
- [ ] `git commit --amend` :: Amending also replaces a commit that has been shared.
- [ ] Delete the repository and upload it again :: You lose the history, and your partner's copy no longer matches anything.
- [x] `git revert` with the hash of that commit :: It adds a new commit that cancels the change. Everyone receives it with a normal pull, and the record stays complete.
:::

## Branches and conflicts {#branches wed}

You must show the figure tomorrow, and tonight you have an idea that could make it better or break it. If you try the idea in the same files, a half-finished experiment sits in the middle of the version that works.

A **branch** is a movable name for a line of commits. It is a second route that starts from the same save point: you can play on in one without touching the other.

:::widget w1-graph Branch, diverge, merge
Circles are commits, boxes are branch names. Watch which label moves when a commit is made.
:::

Here is the same story in the project. We create a branch `rain`, change the title there, then change the same line on `main`.

```bash run
git switch -q -c rain
perl -pi -e 's/title=f"Fremont Bridge, /title=f"Dry days only, /' labs/lab1_figure.py
git commit -q -am "Title for the dry-day version"
git switch -q main
perl -pi -e 's/title=f"Fremont Bridge, /title=f"Fremont Bridge, Seattle, /' labs/lab1_figure.py
git commit -q -am "Name the city in the title"
git log --oneline --graph --all
```

The option `-am` stages all changes to files that Git already tracks and commits them. The graph shows two lines that separate. Now merge:

```bash run fail
git merge rain
```

This is a **merge conflict**. It is a question, not a failure. Both sides changed the same line, and Git does not guess which one you want.

```bash run
grep -n -A 5 '<<<<<<<' labs/lab1_figure.py
```

Between `<<<<<<<` and `=======` is the version of the branch you are on. Between `=======` and `>>>>>>>` is the version of the branch you are merging. To solve it:

:::steps
1. Edit the file so that it contains what you actually want. That may be one side, the other, or a mixture.
2. Delete all three marker lines.
3. **Run the code.** A file without markers can still be wrong.
4. `git add` the file and `git commit`.
:::

```bash run
uv run python - <<'EOF'
import re, pathlib
p = pathlib.Path("labs/lab1_figure.py")
text = re.sub(r"<<<<<<< HEAD\n(.*?)=======\n.*?>>>>>>> rain\n", r"\1", p.read_text(), flags=re.S)
p.write_text(text)
EOF
uv run python labs/lab1_figure.py | tail -n 1
git commit -q -am "Merge rain, keep the general title"
git log --oneline --graph | head -n 6
```

(The small Python program keeps the first side. In practice you would do this in your editor.)

:::deep When Git merges without a conflict, is the result right?
Not necessarily. Git compares lines of text and does not understand your program. Suppose one branch renames the function `daily_totals` to `totals_by_day` and changes every use of it. On another branch, your partner adds a new call to `daily_totals` in a different file. No line was changed by both, so Git merges in silence, and the program fails when the new line runs. A clean merge means that Git could combine the text. It does not mean that the program is correct. This is why tests are run after a merge, not only before it.
:::

:::quiz
Git reports a conflict in `lab1_figure.py` and shows two different versions of the title line between its markers. What does that tell you?
- [ ] One of the branches contains an error. :: Both versions can be perfectly good. They are only different.
- [ ] The repository is damaged. :: The merge is paused. `git merge --abort` takes you back to the state before it.
- [x] Both branches changed the same place, and a person must decide what the result should be. :: Git has the text of both sides. It does not have your intention.
- [ ] You must delete one of the branches. :: You only need to edit the file, test it, and commit.
:::

:::exercise A conflict without damage
Create a branch `short-readme`, change the first line of `README.md` there and commit. Go back to `main`, change the same line differently, commit, and merge. Before you solve the conflict, leave the merge with one command and show that nothing was lost.
---solution---
```bash run
git switch -q -c short-readme
perl -pi -e 's/.*/# Bridge lab/ if $. == 1' README.md && git commit -q -am "Shorter title"
git switch -q main
perl -pi -e 's/.*/# bridge-lab, spring 2027/ if $. == 1' README.md && git commit -q -am "Add the term"
git merge short-readme | tail -n 1
git merge --abort
git status --short
head -n 1 README.md
```
`git merge --abort` restores the state before the merge. `git status --short` prints nothing, so the working folder is clean, and both branches still have their own commit.
:::

## GitHub: a place to meet {#github wed}

Your laptop falls into the river the night before the deadline. Or your partner repaired the analysis yesterday, and your computer still gives yesterday's wrong answer. Both problems have the same cause: the saves exist on one computer only.

Git works entirely on your computer. **GitHub** is a website that stores a copy of a repository so that other people, and other computers, can reach it. That copy is called a **remote**, and by convention its name is `origin`. It is cloud storage for your save points, but nothing is sent until you type `git push`.

```bash
git clone https://github.com/<user>/<repo>.git   # copy a remote repository to this computer
git push                                          # send my new commits to the remote
git pull                                          # fetch new commits and merge them
```

We can show the mechanism without the internet, because a remote can also be a folder. Below, still in `git-practice`, the folder `hub.git` plays the part of GitHub and `partner` plays the part of another computer. We name this remote `demo-hub`.

```bash run
git init -q --bare ../hub.git
git remote add demo-hub ../hub.git
git push -q -u demo-hub main
git clone -q ../hub.git ../partner
ls ../partner
```

The partner received every commit. What is missing? There is no `.venv` and no `data/clean`, because we never committed them. A clone shows you exactly what a stranger will see. That makes it the best rehearsal you can do alone. On your computer, `uv run` builds the missing environment first:

```bash run
cd ../partner
uv run python labs/lab1_figure.py | tail -n 1
git log --oneline | wc -l
cd ../git-practice
```

:::key The empty-folder test
Before you say "it works", clone your own repository into a new, empty folder and run `uv sync --locked` and then the command from your README. It takes a few minutes and finds most problems: a file you forgot to add, an absolute path, a missing library.
:::

One exception. A clone on your own computer still shares your operating system, your fonts and your installed programs. It is a good rehearsal, and a real second computer is better. [Lab 1](lab1.html) walks you through the rehearsal.

### Pull requests

When several people share a repository, they rarely push straight to `main`. They push a branch and open a **pull request**, a page on GitHub that shows the diff and asks others to comment before it is merged. The word is odd: you *request* that someone *pulls* your changes. A project team can use pull requests to check each other's work.

A useful review comment names the line, the consequence and a way to check. Compare these:

| Weak | Useful |
|---|---|
| "Looks good." | "I cloned it and ran the README command. Weekday 08:00 is 428.9, same as in your README." |
| "This is confusing." | "Line 15 uses `> 5`, so Saturday counts as a weekday. Is that intended? `print(weekend.mean())` should be close to 2/7." |

:::quiz
You committed your work, but your partner's clone does not contain it. What is the most likely reason?
- [ ] The commit message was empty. :: Git normally refuses an empty message, so there would be no commit.
- [x] You have not run `git push`. :: A commit is stored on your computer. Only a push sends it to the remote.
- [ ] Your partner needs the same version of Python. :: That may matter for running the code, not for receiving files.
- [ ] The files are too small for GitHub. :: There is no minimum size.
:::

## What must never go in {#secrets opt}

A repository remembers everything, and a public one shows it to everyone. Three kinds of files should stay out.

**Secrets.** Passwords, access tokens and API keys. Deleting the file in a later commit does *not* remove it, because the earlier commit still contains it. Watch:

```bash run
cd ../partner
echo 'API_KEY=not-a-real-key-123' > .env
git add .env && git commit -q -m "Add settings"
git rm -q .env && git commit -q -m "Remove settings"
ls -a | grep '^.env$' || echo "the file is gone from the folder"
git log --all --oneline -S 'not-a-real-key' 
git show HEAD~1:.env
cd ../git-practice
```

The option `-S` searches the whole history for a piece of text, and it takes a second. If a real key was ever pushed, assume that someone has it: **cancel the key** at the service that issued it. Cleaning the history comes afterwards. GitHub's guide to [removing sensitive data](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository) says the same.

**Personal data.** Names, student numbers, health records, exact locations. If you may not publish it, it may not enter the repository. Making the repository private later does not recall the copies that exist.

**Large or derived files.** GitHub [blocks files above 100 MiB](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github). Even below that, a large file that changes often makes every clone slow. Commit the script that creates the file, and the source of the original data.

A `.gitignore` file lists patterns that Git should not offer to track:

```bash run
cat .gitignore
git status --short --ignored
```

`!!` marks ignored files. Note that `.gitignore` only affects files that are *not yet tracked*. If a file was committed before, adding its name to `.gitignore` changes nothing.

:::quiz
You pushed a real access token to a public repository five minutes ago. What comes first?
- [ ] Delete the file and push again. :: The token remains in the earlier commit, and programs search public repositories for keys all the time.
- [ ] Make the repository private. :: This helps from now on, but anyone may already have a copy.
- [x] Cancel the token at the service that issued it. :: Once it is cancelled, the copies are worthless. Clean the repository after that.
- [ ] Add the file to `.gitignore`. :: `.gitignore` does not affect files that are already tracked, and it never changes history.
:::

## Same code, same data, different answer {#determinism opt}

Suppose the paths are relative, the code is committed and the libraries are locked. Results can still differ. There are four common reasons, and each has a small cure.

### Random numbers

```python run
import numpy as np
x = np.random.default_rng().normal(size=1000)      # no seed
y = np.random.default_rng().normal(size=1000)
print("unseeded runs agree:", x.mean() == y.mean())

a = np.random.default_rng(2027).normal(size=1000)  # seeded
b = np.random.default_rng(2027).normal(size=1000)
print("seeded runs agree:  ", a.mean() == b.mean(), round(a.mean(), 4))
```

A **pseudo-random generator** is a deterministic recipe. The **seed** chooses its starting point, so the same seed followed by the same calls gives the same sequence, provided the library version and the platform are compatible. A script without random steps, such as this week's figure, needs no seed. A seed makes a result repeatable. It does not make it *typical*:

```python run
means = np.array([np.random.default_rng(s).normal(size=20).mean() for s in range(1000)])
print("true mean: 0")
print("largest sample mean over 1000 seeds:", round(means.max(), 3), "at seed", means.argmax())
```

Every one of these experiments is reproducible. The one with the largest mean would be a badly misleading thing to report. If you try many seeds and publish the best, the stranger can repeat your number and will still learn nothing true. [Week 4](week4.html) shows how to use many seeds honestly.

### Order

Python's `set` has no promised order, and for text the order can change from one run to the next.

```bash run
for s in 1 2 3; do
  PYTHONHASHSEED=$s uv run python -c "print(list({'rain', 'sun', 'snow', 'wind'}))"
done
```

Here `PYTHONHASHSEED` fixes what Python normally chooses at random at each start. If you number the categories in the order of a set, the numbering changes from run to run. The cure is `sorted(...)`. The same is true for SQL: without `ORDER BY`, the order of rows is not promised.

### Floating-point arithmetic

```python run
print(0.1 + 0.2 == 0.3)
print((1e16 + 1.0) - 1e16)
print((1e16 - 1e16) + 1.0)
```

An ordinary Python `float` keeps about 16 significant digits, and most operations round their result. The last two lines add the same three numbers in a different order, and one of them loses the 1 completely. Library functions sum large arrays in blocks, and different processors may use different blocks. So compare floats with a tolerance, for example `math.isclose(a, b, rel_tol=1e-9)`, add `abs_tol` when the true value may be zero, and do not report twelve digits.

### The outside world

Data on a website changes, and "today" changes every day. A script that downloads the latest counts gives a new answer each month. The cure is a **snapshot**: a frozen copy with a date and a **checksum**, a short code computed from every byte of the file. Our project has one, and a test that compares it. (On macOS, type `shasum -a 256` if `sha256sum` is missing.)

```bash run
sha256sum data/raw/weather_daily.csv | cut -c 1-16
grep weather data/raw/SNAPSHOT.json | cut -c 1-45
uv run pytest -q 2>&1 | tail -n 1 | cut -d' ' -f1-2
```

:::predict What happens to the checksum if a spreadsheet program opens the file and saves it with one date format changed?
It becomes a completely different code. A checksum does not say how much changed, only that something did. Let us change a single character in a copy:

```bash run
sed '2s/18.0/18.1/' data/raw/weather_daily.csv > data/clean/weather_touched.csv
sha256sum data/raw/weather_daily.csv data/clean/weather_touched.csv | cut -c 1-16
```

This is also why the project has a `.gitattributes` file. On Windows, Git may change line endings when it checks out a text file. That would change the checksum although no number changed, so we ask Git to leave the raw data alone.
:::

:::quiz
A script splits the data at random, fits a model and reports a score. It gives 0.7312 on your laptop and 0.7298 on your partner's, with the same commit and the same `uv.lock`. What should you check first?
- [ ] Whether the laptops have the same amount of memory :: Too little memory causes a crash, not a small change in the third digit.
- [x] Whether every random step receives a fixed seed :: The script has a random split, so this is the cheapest explanation to test. Differences from rounding are usually many digits smaller.
- [ ] Whether Git changed the numbers :: Git compares and stores exact content. The hash would be different.
- [ ] Nothing, because the values are close enough :: They may be, but you cannot know that until you can explain the difference.
:::

:::exercise Find the hidden randomness
This function is meant to be reproducible. It is not. Find the reason and repair it.

```python
import random
def sample_days(days, k):
    random.seed(2027)
    return random.sample(list(set(days)), k)
```
---solution---
The seed is fixed, but the list it samples from comes from a `set` of texts, whose order can change between runs. The same random positions then select different days.

```python run
import random
def sample_days(days, k, seed=2027):
    rng = random.Random(seed)            # a private generator, no global state
    return rng.sample(sorted(set(days)), k)   # a fixed order before sampling

print(sample_days(["Tue", "Mon", "Fri", "Mon", "Wed", "Thu"], 3))
print(sample_days(["Wed", "Thu", "Mon", "Tue", "Fri", "Fri"], 3))
```
The two inputs contain the same days in a different order, and the function now returns the same sample. Using `random.Random(seed)` also avoids changing the generator that the rest of the program uses.
:::

## A README and a claim that can fail {#readme wed}

Your partner has all your files and runs your program. It prints 428.9. Is that right or wrong? Only you know, unless you have written it down.

A stranger opens `README.md` first. Six lines are enough if they are the right ones:

```markdown title="README.md"
# Weekday and weekend cycling on the Fremont Bridge

Figure 1 shows the mean recorded count by hour of day in 2025.
The counter may include scooters.

    uv sync
    uv run python labs/lab1_figure.py     # writes figs/lab1.png in a few seconds

Expected: weekday 08:00 = 428.9, weekend 08:00 = 61.9
Data: City of Seattle (public domain), snapshot of 2026-11-30, in data/raw/
```

The line that people forget is *Expected*. Without it, the stranger can see that the script ran, but not that it gave the right answer.

A result is easier to trust when four things stand next to it: the claim, the way to reproduce it, the evidence, and what could still be wrong. Here they are for this week's figure.

:::note A claim with its evidence
**Claim.** In 2025, the mean recorded count at 08:00 on weekdays was more than six times the weekend mean.

**Reproduce.** `uv run python labs/lab1_figure.py`, from a clean clone.

**Evidence.** 428.9 against 61.9, a ratio of 6.9. A fresh clone in an empty folder printed the same numbers.

**What could still be wrong.** Public holidays from Monday to Friday are counted as weekdays, and they may look more like weekends. We have not measured how much that matters. The counter records bicycles on this bridge, not in Seattle. The city's documents call it a "bicycle and scooter" counter, so some of the counts may be scooters.
:::

The last part is the hardest and the most valuable. "Nothing" is never the answer. If you cannot think of a weakness, look at each word of the claim and ask how the data could mislead you about it.

:::predict The example says "more than six times the weekend mean". What could have proved it wrong, and is one strange week enough to create it?
A ratio of 6 or less would refute the claim, so first recompute the ratio in a second way. Then ask how fragile it is: leave out each period of seven days in turn, and see how far the ratio moves.

```python run
import numpy as np
e = d[(d["timestamp"].dt.year == 2025) & (d["timestamp"].dt.hour == 8)].dropna()
x, we = e["total"].to_numpy(), (e["timestamp"].dt.day_of_week >= 5).to_numpy()
ratio = lambda keep: x[keep & ~we].mean() / x[keep & we].mean()
n = len(x)
print("days:", n, " ratio:", round(ratio(np.ones(n, bool)), 2))
out = []
for i in range(n - 6):
    keep = np.ones(n, bool); keep[i:i + 7] = False
    out.append(ratio(keep))
print("leaving out any 7 days:", round(min(out), 2), "to", round(max(out), 2))
```

No single week is responsible. A different question is whether 2025 was typical:

```python run
g = d.assign(year=d["timestamp"].dt.year, we=d["timestamp"].dt.day_of_week >= 5)
g = g[(g["timestamp"].dt.hour == 8) & g["year"].between(2013, 2025)]
r = g.pivot_table(index="year", columns="we", values="total", aggfunc="mean")
print((r[False] / r[True]).round(1).to_string())
```

These other years cannot refute a claim about 2025, but they teach something new. The ratio fell by more than half from 2019 to 2020. By 2025 it was back inside the range of 2013 to 2019, though still below the value of 2019. When did the change start, and when did it end? That is a question for [week 7](week7.html).
:::

:::exercise Write a claim that can fail
Improve these three claims so that each could be shown false by a calculation on our data. (a) "Cycling is popular in Seattle." (b) "Rain matters." (c) "The counter is reliable."
---solution---
There are many good answers. For example:

(a) "The mean daily total in 2025 was above 2,500." One number decides it.

(b) "In 2025, the median daily total on days with more than 5 mm of precipitation was at least 20% lower than on days with none." It names the measure, the groups and the size.

(c) "Between 2013 and 2025 there is no period of 24 consecutive hours with a count of zero." This can fail, and it says which kind of unreliability you looked for.

```python run
from src.bridge import load_weather, daily_totals
day = daily_totals(d).merge(load_weather(), on="date")
y = day[day["date"].dt.year == 2025]
print("(a) mean 2025:", round(y["total"].mean()))
wet, dry = y[y["precip_mm"] > 5]["total"].median(), y[y["precip_mm"] == 0]["total"].median()
print("(b) wet / dry median:", round(wet / dry, 2))
zero = day[day["date"].dt.year.between(2013, 2025) & (day["total"] == 0)]
print("(c) days with total 0, 2013 to 2025:", len(zero))
```
For (c) we looked at calendar days. A gap of 24 hours that starts at noon would not appear here, so this check is weaker than the claim. Measure the runs themselves:

```python run
x = d[d["timestamp"].dt.year.between(2013, 2025)].sort_values("timestamp")
z = x["total"].eq(0)
run = z.groupby((~z).cumsum()).sum()
print("longest run of zero hours, 2013 to 2025:", int(run.max()))
```
A new group starts at every hour that is not zero, so the sum of each group is the length of one run. The longest run is far below 24 hours, and claim (c) survives.
:::

## Common mistakes {#mistakes}

| What you see | What usually happened | What to do |
|---|---|---|
| `No such file or directory` | You are in a different folder from the one you think | `pwd`, `ls`, then fix the path |
| `not a git repository` | You are outside the project, or never ran `git init` | `cd` into the project |
| `ModuleNotFoundError` | You ran `python` instead of `uv run python`, or never added the library | `uv run ...`, `uv add ...` |
| `nothing to commit` | You forgot to save the file, or to stage it | save, `git status`, `git add` |
| The push is rejected | The remote has commits that you do not have | `git pull`, solve conflicts, test, push |
| A screen full of text and no prompt | A pager such as `less` is waiting | press `q` |
| An editor opens when you commit | You left out `-m` | write a message, save, close it |

:::qa What if I committed to `main` but wanted a branch?
If you have not pushed yet: `git switch -c my-branch` creates a branch at the current commit, so your work is safe there. Make sure `git status` is clean, run `git fetch`, and check with `git log --oneline --all --graph` that the new branch holds your commits. Then `git switch main` and `git reset --hard origin/main` puts `main` back to the state of the remote.
:::

:::qa How often should I commit?
When something works, or before you try something risky. A good commit can be described in one sentence without the word "and". Three to ten commits for a small analysis is normal.
:::

:::qa Do I need the command line if my editor has Git buttons?
Use the buttons if you like them. They run the same commands. Learn the commands anyway, because error messages, documentation and agents speak in commands.
:::

:::qa Is Docker better than a lock file?
A container also fixes the operating system and system libraries, so it controls more. It also costs more to learn and maintain. For projects written only in Python, a lock file removes most of the differences. Reach for a container when the project depends on software outside Python.
:::

:::quiz Final check
A repository has a clear README, relative paths and fixed seeds, but no lock file. Your partner runs it and gets your exact numbers. Which conclusion is justified?
- [ ] The lock file was unnecessary. :: Today the current versions happened to match. The missing file matters on the day they do not.
- [ ] The analysis is correct. :: The partner repeated your calculation. If it contains a mistake, both of you now have the mistake.
- [x] The result can be reproduced today, and it could stop being reproducible after a library update. :: The claim is exactly as wide as the evidence: one partner, one day, the versions available then.
- [ ] The result will hold for other bridges. :: That would be a claim about new data. Nothing in this check touches it.
:::

## Reference {#reference ref}

| Task | Command |
|---|---|
| Where am I? What is here? | `pwd`, `ls -l`, `ls -a` |
| Move | `cd folder`, `cd ..`, `cd ~` |
| Look at a file | `head -n 5 f`, `tail -n 5 f`, `less f` (quit with `q`) |
| Count lines, find lines | `wc -l f`, `grep 'text' f`, `grep -c 'text' f` |
| One column, sorted as numbers | `cut -d, -f2 f \| sort -n` |
| Save output, add output | `cmd > f`, `cmd >> f` |
| State, change, draft | `git status`, `git diff`, `git diff --staged` |
| Record | `git add f`, `git commit -m "why"` |
| History | `git log --oneline --graph --all` |
| Undo edits, undo staging | `git restore f`, `git restore --staged f` |
| Undo a shared commit | `git revert <hash>` |
| Branch and merge | `git switch -c b`, `git switch main`, `git merge b`, `git merge --abort` |
| Exchange with GitHub | `git clone <url>`, `git push`, `git pull` |
| Build the environment | `uv sync` |
| Add a library, run a script | `uv add name`, `uv run python f.py` |

**Before you ship**

- [`git status`](#git) is clean, and everything is pushed.
- The README names one command and the expected number.
- `uv.lock` is committed, and nothing was installed with `pip`.
- No absolute paths, no secrets, no personal data.
- You cloned the repository into an empty folder and ran the command there.

**Read more**: [The Missing Semester](https://missing.csail.mit.edu/) (MIT, shell and Git), [Pro Git](https://git-scm.com/book/en/v2) (free book, chapters 1 to 3), [uv projects](https://docs.astral.sh/uv/guides/projects/).

## Key terms {#terms ref}

:::cards
- Reproducible :: The same data and the same code give the same answer, for someone other than the author.
- Replicable :: A new study with new data reaches a consistent answer.
- Shell :: A program that reads a line of text, runs the command and shows the result. Bash is one.
- Current folder :: The folder from which the shell looks up relative paths. Print it with `pwd`.
- Absolute path :: An address from the top of the disk. It is valid on one computer only.
- Relative path :: An address from the current folder. It is portable if everyone starts in the same place.
- Pipe `|` :: Sends the output of one command into the next.
- Commit :: A permanent snapshot of the project with an author, a time and a message.
- Staging area :: The draft of the next commit. `git add` copies content into it.
- Hash :: An identifier computed from content. A different content gives a different hash.
- Diff :: The line-by-line difference between two versions: `-` removed, `+` added.
- `HEAD` :: The commit you are currently on. `HEAD~1` is the one before it.
- Branch :: A movable name for a line of commits.
- Merge conflict :: Both sides changed the same place, and a person must choose the result.
- Remote :: A copy of the repository somewhere else, usually on GitHub, usually called `origin`.
- Pull request :: A page that shows a diff and asks others to review it before merging.
- `.gitignore` :: Patterns for files that Git should not start tracking. No effect on files already tracked.
- Lock file :: The chosen version and checksum of every package, for each supported Python version. In this course, `uv.lock`.
- Virtual environment :: A private folder of libraries for one project. In this course, `.venv/`.
- Seed :: The starting point of a pseudo-random generator. It makes a run repeatable, not typical.
- Checksum :: A short code computed from every byte of a file. Any change gives a new code.
- Snapshot :: A frozen, dated copy of data that would otherwise keep changing.
:::
