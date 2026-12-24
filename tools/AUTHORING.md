# Authoring contract

Read this, then read `content/week1.md` and `content/widgets/w1-*.html`: they are the reference for depth, tone and structure.
You edit only the files you were assigned. Pages are built from `content/<page>.md`; never edit `*.html` in the root.

## The course in ten lines
- *Claim, Check, Ship*: seven weeks of lectures (Monday one period, Wednesday two; the lecturer explains and demonstrates about 125 of the 150 minutes), 15 to 20 students at NSYSU (Taiwan), year-2 undergraduates to master's (MATH457 / MATH608), mostly applied mathematics. English is their second language. For what they know, see the next section. Afterwards they spend two weeks at UW Statistics in Seattle (topics to be determined).
- Every week: make a claim, find the cheapest tool that could refute it, commit the result. Every chapter contains a result that looks right and is wrong.
- Weeks: 1 shell/Git/uv; 2 coding agents (OpenCode, model `opencode/big-pickle`, free, no key); 3 DuckDB/pandas/Pandera; 4 simulation, bootstrap, permutation, distance concentration; 5 validation, leakage, pipelines, permutation importance; 6 Hypothesis, Z3, Lean 4; 7 change points (`ruptures`); the guest lecture is to be determined.
- Project: `starter/` (students call it `bridge-lab`). Run things from its root with `uv run ...`. Helpers in `src/bridge.py`: `load_hourly()`, `load_weather()`, `daily_totals(hourly)`.
- There is no weekly homework and nothing to read before class. Chapters are for review after the lecture. Labs are optional practice for one person: no teams, no exchange, nothing to hand in. Graded work is described on the course site only.

## Who reads this, and why should they care
- Assume first-year calculus, linear algebra and a basic programming course (language unknown). Assume **no** shell, Bash, Git, diff, SQL, NumPy, pandas, probability, statistics or formal logic. Explain each of these where it first appears, and bridge from calculus or linear algebra when it is natural.
- **Every section answers "why should I learn this?" before it defines anything**: one to three sentences with a concrete situation in which not knowing it hurts. No hype, no invented statistics.
- When something feels too hard, add the missing step. Do not add required work: preparation pages are optional reading.

## One set of comparisons
The real term always comes first, then the comparison, then at once where it breaks. No characters, points, badges or named commercial games. Do not invent further comparisons for these terms.

| Term | Say it is like | Where it breaks |
|---|---|---|
| terminal and shell; a script | the command console of a game; a small mod (commands in a file that others can run) | it works on your real files |
| current folder; relative and absolute path | the room you are in; directions from here, an address | two terminals can be in two rooms |
| Git; commit; log | the save system; a save point with a note; the list of saves | Git never saves by itself, and old saves stay |
| `git add` (staging) | packing the box before you close it | games save everything |
| diff | spot the difference between two saves | it works by whole lines and does not say why |
| `git restore`; `git revert` | load the last save; a new save that cancels an old one | unsaved work is lost; time does not go back |
| branch, merge | a second route from the same save | games cannot combine two routes |
| GitHub, push, clone | cloud storage for saves | nothing is sent automatically |
| lock file; seed | the exact game version and add-ons; the world seed | the operating system can still differ |
| coding agent; brief; test | a team-mate who acts; the mission text; the condition for "done" | it knows only what you wrote; a test covers only what it checks |
| grain; key; join; fan-out | what one row stands for; the student number; matching two class lists; a student with two phone numbers is counted twice | names look like keys and are not |
| NULL | an unanswered question, not a score of zero | `NULL = NULL` is unknown |
| simulation; standard error | replaying a level with different luck; how much the average score moves | you wrote the rules of that world; real data are one replay |
| confidence interval; bootstrap | a net that catches the true value in about 95 of 100 replays; drawing cards from your own data and putting each back | this one net caught it or did not; it cannot show what the data never contained |
| permutation test; p-value | dealing the group labels again; how often luck alone does at least this well | neighbouring days are related; it is not the probability that the claim is false |
| training and test set; leakage; cross-validation | practice questions and the exam; exam questions in the practice set; each chapter takes a turn as the exam | leakage is usually an accident; the turns are not independent |
| property test; Z3; Lean | a tireless play-tester; a search through every allowed case; a referee who checks every step | finding nothing is no proof; it may answer "unknown"; it cannot tell whether you stated the right claim |

## Verified facts about the data (use these, do not invent others; compute anything else)
- `data/raw/fremont_hourly.csv`: `timestamp,total,nb,sb`; 124,128 rows, every hour 2012-10-03 00:00 to 2026-11-30 23:00, no duplicate and no absent timestamps. Always `total = nb + sb`.
- 30 rows have NULL counts. 14 are 02:00 on the March daylight-saving Sunday, an hour that did not exist. The other 16: 2013-06-14 09-10h, 2015-04-21 11-13h, 2023-04-18 00-10h (sensor gaps).
- **2026-11-13 00:00 to 2026-11-18 12:00: 133 consecutive hours of 0** (120 of them fill the five whole days 13 to 17 November). Not NULL, passes a naive range check, almost certainly not zero cyclists. Cause unknown: say so.
- Mean daily total: 3252 (2019), 2111 (2020), 1961 (2021), 2821 (2025), 3541 (2026, to Nov). The 2020 drop coincides with COVID-19; the data alone does not prove the cause.
- The city's own documentation disagrees with itself: the description says `NB` is the *east* pathway, the column description says *west* sidewalk. The dataset title now says "Bicycle and Scooter". So say "the `nb` column", not "northbound cyclists".
- `data/raw/weather_daily.csv`: `date,tmax_c,tmin_c,precip_mm,wind_kmh`; 5,172 days, no NULLs. Joining hourly to daily weather on date is 24:1.
- Leakage traps: `nb`+`sb` gives `total`; tomorrow's *observed* weather is not known today.

## Depth required (minimums; the sister site's chapters are the yardstick)
| | Weekly chapter | Lab | Theory | Preparation / toolbox |
|---|---|---|---|---|
| Words of prose | 5500 | 1800 | 4500 | 2500 |
| Interactive widgets | 5 (2+ with `DS.stepper`) | 1 | 4 | 2 |
| `run` code blocks with real output | 14 | 5 | 9 | 7 |
| Quizzes (4 options, every option explained) | 16 | 4 | 12 | 8 |
| Exercises with solutions | 6 | 3 | 5 | 3 |
| `:::predict` | 3 | 2 | 2 | 1 |
| Flashcards | 20 | 0 | 16 | 12 |
| Sections (`##`) | 9 to 13 | 5 to 8 | 7 to 11 | 5 to 9 |

`statistical_english` is a language page: it needs only the `run` blocks whose results are read aloud.
Depth means mechanism, worked example, failure case, and a check. Never pad: if a paragraph teaches nothing, delete it.
Weekly chapters: tag what the lecturer covers in the first class of the week `mon` (shown as Class 1) and in the second class `wed` (Class 2), the rest `opt`. The intro names the two or three sections to reread if you have thirty minutes. Finish with "Common mistakes", "Reference" (`ref`), "Key terms" (`ref`, the cards).

## Voice
- Speak to "you". Short, plain sentences for second-language readers. Define a term in the sentence where it first appears; spell out abbreviations once. No idioms, no hype, no jokes that need culture, no em dashes, no emoji.
- Start each section with the problem, then the tool. Show the wrong version, then why it is wrong, then the fix.
- Claims must be exactly as strong as the evidence. "Suggests", "in this sample", "with this seed". Name assumptions.
- Teach; do not narrate production. No "in this version", "we verified", "as the notes say".
- British spelling (generalise, colour) in prose. No Chinese characters anywhere.
- External facts (product behaviour, versions, limits, prices): check the official page first and link it. If you cannot confirm it, leave it out.

## Syntax
Page starts with `# Title`, then an intro (rendered as a guide box: what you will be able to do, how to use the page, in 80 to 150 words), then `## Section title {#id tag}`; tag is one of `mon wed opt ref` or absent. Ids are unique, short, kebab-case. Cross-page link: `[text](week3.html#fanout)` (only to ids that exist). Use `###` inside sections. GitHub tables, `$inline$` and `$$display$$` math (LaTeX) work. Write a literal dollar as `\$`.

Code fences: a language gives a copyable panel (`python bash sql toml json yaml markdown lean prompt diff powershell smt rust`); `text` (or none) is plain output. `title="labs/x.py"` sets the caption.
- ` ```python run ` executes at build time and prints the **real** output below. One session per page, in order, starting in a fresh copy of `starter/`. Options: `fail` (exception expected), `fig` (shows the current Matplotlib figure as inline SVG; style is preset, use `figsize` near (8,3.6), do not call show/savefig), `noout`, `hide`, `session=name`.
- ` ```bash run ` is the same for shell (git identity and dates are fixed; no network). Never type an output by hand. If something cannot run at build time (needs an agent, a browser, a login), show the command without `run` and describe what to look for.
- Seed every random generator: `np.random.default_rng(2027)`. Keep each page's total run time under 60 seconds. Print rounded numbers. Avoid printing timings.

Containers (close with the same number of colons; nest by using more colons outside; fences inside are fine):
```
:::note Title        also: key warn check grad seattle theorem proof definition   (title optional)
:::predict Question shown         body = the answer, hidden until opened
:::qa Question / :::deep Title    collapsible extras
:::quiz Optional label
Question in Markdown.
- [ ] option :: why it is wrong
- [x] option :: why it is right
- [ ] option :: why it is wrong
:::
:::exercise Title
Task.
---solution---
Worked solution (may contain run blocks).
:::
::::tabs
== Python
(fence)
== SQL
(fence)
::::
:::steps      (wrap one numbered list)
:::cards      one per line:  - front :: back
:::widget w3-fanout Title of the widget
One or two sentences: what to do and what to notice.
:::
```
A quiz describes a concrete situation with values or code, not a definition to recall. Feedback names the mistake, its consequence and the right step, in one or two sentences. An exercise needs real work: a calculation, a repair or a judgement, and its solution shows the working and explains the result.
Vary the position of the correct quiz option. Wrong options must be mistakes a student would really make; feedback names the wrong step.

## Widgets
File `content/widgets/<name>.html`, name prefixed by page (`w3-`, `inf-`, `risk-`, `dens-`, `hd-`, `xai-`, `nn-`, ...). Markup plus one `<script>(()=>{ ... })()</script>`. Every id starts with the widget name. Use the `DS` library (`tools/site.js`): `DS.rng(seed)`, `DS.plot`, `DS.svg/el`, `DS.stepper(root,{frames,draw})` with `frame.say` as the narration, `DS.slider`, `DS.button`, `DS.table`, `DS.hist`, colours `DS.C`. CSS classes: `viz-grid viz-two controls btn main on status tiles tile legend mini hi good bad dim`.
- A widget must show a mechanism that text or a table cannot. No decoration. It must be readable before any click, work by keyboard, and fit 360 px width. SVG text at least 12 px in a 640-wide viewBox.
- Draw the mechanism with `DS.svg` or `DS.plot`: rows of two tables linking up and multiplying, a distribution filling in, a fold moving, a line being fitted, a distance ring thinning. Show the actual values at each step, and let the reader change an input that changes the outcome. A table with a moving highlight or a label that says "Current" is not acceptable. Compare `w1-areas`, `w1-graph` and `w1-pipe`.
- Never put a table or light highlight inside a `.status` box (white text on a dark background).
- Fixed seeds; no `Math.random()`, no network, no external library, no LaTeX inside JS strings. Colour must not be the only signal.
- If numbers imitate real data, say "simulated" in the caption.

## Banners

Every page has a banner: two colours (`tint`), which give the card a very pale wash, and one indigo word (`accent`) in `tools/pages.json`, and a figure in `content/_hero/<page>.svg`.

- The figure is computed, never drawn by hand. Its code is in `tools/hero/` (`home.py`, `weeks.py`, `labs.py`, `theory.py`; shared shapes in `kit.py`) and asserts its numbers against the data or the printed output of the page.
- Draw and rebuild: `cd starter && uv run --offline python ../tools/hero_art.py week3`, then `.venv/bin/python tools/build.py week3` from the root. Without a page name all figures are drawn.
- 480 x 350 units, text at least 15 units, no `id`, a caption of at most nine words. Say so in the figure when the data are simulated.
- Colours come only from `kit.py`: `GOLD GREEN BLUE RED` are deep for text and lines and become paler areas automatically, `tint()` and `ink()` give transparent ones, text on a coloured area is `INK`. No other colour values in the figure files. Blue is the data, gold the discovery, green a check that passed, red a mistake. Never rely on colour alone.
- A banner must not answer a predict box, a quiz or a task on its own page. Ask the question instead.
- `thumb_week1` to `thumb_week7` appear on the home page and on the course site. After a change copy them to `_includes/art/week1.svg` and so on in the course site; `course_home.svg` becomes `_includes/art/calendar.svg`.

## Before you hand over
```
python3 tools/examples.py <page>          # run the code, store outputs
.venv/bin/python tools/build.py <page>       # must succeed; compare the printed counts with the table above
node tools/browser_check.js <page>        # presses every control; must report no problem
python3 tools/check.py <page>
```
Look at the screenshots it saves in `tools/test-runs/`.

Write one page completely, build and check it, then start the next.
