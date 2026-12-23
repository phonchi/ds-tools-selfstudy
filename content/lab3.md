# Lab 3: Sabotage and contracts

### What you will find out

A program will damage a copy of the bridge data in three ways and will not tell you which. You will find the damage with SQL queries, open the answer, and then turn your findings into a contract: a set of automatic checks that rejects each kind of damage and still accepts the original file.

This lab is optional practice for one person, after the lecture. Nothing is handed in. The core takes about 80 minutes, and you can stop after any section. You need the project folder `bridge-lab` from [Set up your computer](setup.html). No internet is needed. If you want to review first, read [Missing hours and clocks](week3.html#missing) in week 3.

## Six ways to damage a table {#learn}

A file arrives with the same name and the same number of rows as last month. Nothing in it says whether a program changed some rows on the way, and an analysis of a damaged file can give numbers that look as tidy as the right ones. This takes about 15 minutes. Before you search for damage, you need to know what the undamaged table looks like. Each row is one labelled hour. Put the Python code of each section in a new file, for example `labs/my_hunt.py`, and run it from `bridge-lab` with `uv run python labs/my_hunt.py`. You can also paste it into the prompt that `uv run python` opens.

```python run
import pandas as pd
original = pd.read_csv("data/raw/fremont_hourly.csv", parse_dates=["timestamp"])
print(original.head().to_string(index=False))
print("rows:", len(original))
print("unique timestamps:", original.timestamp.nunique())
```

The program can plant six classes of defect. The table names them and says what evidence each one leaves.

| Class | What the program does | Evidence to look for |
|---|---|---|
| `duplicate` | Copies existing rows | A repeated timestamp |
| `absent` | Deletes rows | An expected timestamp with no row |
| `negative` | Changes the sign of all three counts | A count below zero |
| `imbalance` | Increases `total` only | `total` differs from `nb + sb` |
| `zero_run` | Writes 0 in all counts for a long interval | A new long run of zeros |
| `partial_null` | Removes `nb` and keeps the others | A row with some counts missing and some present |

:::predict If a program deletes one hour and copies a different hour, does the number of rows change?
No. One row is lost and one is added, so the row count is the same. You must look at the keys. A [key](week3.html#grain) is a column whose value is different in every row, here the timestamp. Compare the timestamps with the expected list, and separately check that no timestamp is repeated.
:::

:::predict Will the check "every count is at least 0" find a broken sensor that reports 0 for two days?
No. Zero is an allowed value. You need a rule about the series, for example a limit on how many consecutive hours can be zero.
:::

### The original is not perfect

Some strange values were in the file before the program touched it. Count the missing values, then look at the end of a suspicious interval in November 2026. The questions are written in SQL, a language for asking questions of tables, and DuckDB is the program that answers them ([First queries](week3.html#sql)). `count(*)` counts all rows and `count(total)` counts only the rows where `total` is not missing, so their difference is the number of missing values.

```python run
import duckdb
con = duckdb.connect()
con.register("original", original)
print(con.sql("""
SELECT count(*) AS rows,
       count(DISTINCT timestamp) AS unique_keys,
       count(*) - count(total) AS missing_total
FROM original
""").df())
```

```python run
print(con.sql("""
SELECT timestamp, total, nb, sb
FROM original
WHERE timestamp BETWEEN TIMESTAMP '2026-11-18 10:00'
                    AND TIMESTAMP '2026-11-18 14:00'
ORDER BY timestamp
""").df())
```

The 30 rows with missing counts include hours that did not exist because of the spring clock change. The zeros run from 13 November at midnight to 18 November at noon, 133 hours. This is almost certainly not a record of zero cyclists, but the cause is unknown. In this lab both are **known issues**: you accept them, write them down, and search for damage that is new compared with the original.

:::quiz
A damaged file has 124,128 rows, the same number as the original, and every count value looks ordinary. Which defects could it still contain?
- [ ] None. Equal row counts show that no row was added or lost. :: The row count is one sum. An added row and a lost row cancel in it, so you must compare the timestamps themselves.
- [ ] Only negative counts. :: Negative counts leave the row count unchanged, but you would see them as values below zero, which are not ordinary.
- [x] Duplicated rows and absent rows in equal numbers. :: Copying four rows and deleting four others keeps the row count and leaves every remaining value ordinary. Only a check on the keys finds it.
- [ ] Only absent rows. :: Deleting rows alone makes the file shorter. The equal count needs an equal number of added rows.
:::

## Get your mystery file {#mystery}

If you plant the damage yourself, you search where you already know it is, and you learn little about your queries. So a program plants it for you. This takes about 5 minutes. Choose a number from 0 to 9. The program uses it as a seed: it selects three of the six classes, and the hours and the size of each one. The same number always gives the same file. Here the number is 3; use your own.

```bash
uv run python labs/lab3_sabotage.py --mystery 3
```

The program prints the location of two files in `data/clean/mystery_3/`:

- `sabotaged.csv` is the damaged copy. Investigate this one.
- `lab3_answer.json` is the answer. Do not open it yet.

The raw file is not changed. The three defects are in different years, so they cannot hide each other. If you want a second round later, choose another number.

## Hunt with SQL {#build}

A query that returns no rows has two explanations: the file has no such damage, or the query is wrong. You can separate them only on a case where you know that the damage is there. This takes about 25 minutes. First run the queries on a small practice case where you know the damage. Then run the same queries on your mystery file.

The practice case has one wrong `total`, one lost hour and one repeated hour.

```python run
import duckdb
import pandas as pd
original = pd.read_csv("data/raw/fremont_hourly.csv", parse_dates=["timestamp"])
suspect = original.copy()
suspect.loc[10, "total"] += 1
suspect = pd.concat([suspect.drop(index=20), suspect.iloc[[30]]],
                    ignore_index=True)

con = duckdb.connect()
con.register("original", original)
con.register("suspect", suspect)
def query(sql):
    return con.sql(sql).df()

print(query("""
SELECT timestamp, count(*) AS copies
FROM suspect GROUP BY timestamp HAVING count(*) > 1
ORDER BY timestamp
"""))
```

`GROUP BY timestamp` puts the rows with the same timestamp into one group, and `HAVING count(*) > 1` keeps only the groups with more than one row ([First queries](week3.html#sql)). The number of copies includes the original row, so 2 copies mean 1 extra row. An absent hour needs a different method, because you cannot select a row that is not there. The anti join keeps each expected timestamp that has no match in the suspect file. The second query below tests the arithmetic.

```python run
print(query("""
SELECT o.timestamp FROM original o
ANTI JOIN suspect s ON o.timestamp = s.timestamp
ORDER BY o.timestamp
"""))
print(query("""
SELECT timestamp, total, nb, sb FROM suspect
WHERE total <> nb + sb ORDER BY timestamp
"""))
```

If `nb` is missing, `total <> nb + sb` is neither true nor false but unknown, and `WHERE` drops the row ([Missing values and logic](week3.html#null)). So the arithmetic query cannot find a partly missing row. That class needs its own query.

:::exercise Find a partly missing row
Write a query that reports the rows where at least one count is missing and at least one is present. Run it on `original` first. What should it return there?
---solution---
```python run
print(query("""
SELECT timestamp, total, nb, sb FROM original
WHERE (total IS NULL OR nb IS NULL OR sb IS NULL)
  AND (total IS NOT NULL OR nb IS NOT NULL OR sb IS NOT NULL)
"""))
```
The first condition finds any missing count. The second removes the rows where all three are missing. In the original, the 30 rows with missing counts have all three missing, so the result is empty. This is what you want: any row that this query returns on your mystery file is new.
:::

The last query finds long runs of zeros. Number the zero hours in order, and subtract that many hours from each timestamp. In the query, `row_number() OVER (ORDER BY timestamp)` does the numbering: 1 for the earliest zero hour, 2 for the next, and so on ([Queries across time](week3.html#windows)). Within one run of consecutive hours the result, called `island` here, stays the same. A gap changes it. So you can group by it.

```python run
print(query("""
WITH zeros AS (
    SELECT DISTINCT timestamp FROM suspect WHERE total = 0
), marked AS (
    SELECT timestamp,
           timestamp - row_number() OVER (ORDER BY timestamp) * INTERVAL 1 HOUR AS island
    FROM zeros
)
SELECT min(timestamp) AS first, max(timestamp) AS last, count(*) AS hours
FROM marked GROUP BY island HAVING count(*) >= 24
ORDER BY first
"""))
```

The practice case shows only the known interval. The limit of 24 hours is a choice for this lab, not a physical fact about the bridge.

### Now your own file

Replace the three statements that create and damage `suspect` with this one. It reads your file; put your own number in the path:

```python
suspect = pd.read_csv("data/clean/mystery_3/sabotaged.csv", parse_dates=["timestamp"])
```

Remember to change `original` to `suspect` in the query for partly missing rows. Write one more query yourself, for counts below zero. Then run all six queries and write down, for each class: found or not found, how many hours, and the first and last timestamp. Write this **before** you open the answer. Exactly three classes should be found. If you have more or fewer, check a query on the practice case before you change your list.

:::quiz
Your zero-run query returns two rows on your mystery file: 13 to 18 November 2026 with 133 hours, and an interval in March 2016 with 36 hours. What do you write down?
- [ ] Two planted zero runs. :: The November interval is also in the original, so the program did not plant it. Compare every finding with the original before you count it.
- [x] One planted zero run, in March 2016, and one known issue. :: The query describes the file, and the comparison with the original tells you what is new. Only the interval in 2016 is new.
- [ ] No planted zero run, because the original has one as well. :: A known run does not explain a different run. The interval in 2016 is not in the original.
- [ ] One planted zero run, in November, because it is the longest. :: Length does not show that a run is new. The longest one was already in the original snapshot.
:::

## Open the answer and compare {#solution}

Until now nobody has checked your list. It can be wrong in two directions: damage that you missed, and damage that you reported and that was never there. This takes about 10 minutes. Open the answer file in your editor, or print it:

```bash
cat data/clean/mystery_3/lab3_answer.json
```

It names the three classes with the number of hours and the first and last hour of each. For a zero run all hours between these two are damaged. For the other classes they are single hours spread over a year. For a duplicate, `hours` is the number of extra rows. The `sha256` value is a checksum of the damaged file, so you can tell later whether the file has changed.

Give yourself one point for each planted class that you found. Subtract one for each class that you reported but was not planted. Subtract one for each class that your queries report on the original, apart from the known issues.

:::widget lab3-score Score an investigation
In this simulated case the planted classes are duplicate, imbalance and zero_run. Tick the classes you would report and watch the score. Then tick a false alarm on the original: a detector that reports everything finds all three classes and still scores badly.
:::

If you missed a class, find the reason. Take the first hour from the answer, select that row from `suspect` and from `original`, and compare them. Then repair the query.

:::quiz
A detector reports all six classes on your mystery file and all six on the original. How useful is it?
- [ ] Very useful, because it found all three planted classes. :: It did find them, but it would report the same for every file. Finding damage counts only if an undamaged file is accepted.
- [ ] Useless, because it missed the planted classes. :: It reported every class, so it missed none. The problem is the false alarms.
- [ ] It cannot be judged, because the original contains known issues. :: The known issues are written down and permitted. Every other alarm on the original is a false alarm that you can count.
- [x] Not useful, because it gives the same report for a damaged and an undamaged file. :: It scores 3 - 3 - 6 = -6. Its report does not depend on the damage, so it tells you nothing about the file.
:::

## Turn your findings into a contract {#contract}

This takes about 25 minutes. Queries need a person who reads the result. A contract runs without you, each time a new file arrives. Open `labs/lab3_contract.py`. It uses Pandera, a Python library in which you write such checks ([Shape, values and contracts](week3.html#contracts)), and already has the `duplicate` check. Each check must describe a kind of damage, not the timestamps you happened to find.

Here is the check for absent hours alone. The function receives the whole table and returns `True` or `False`. In Python, `lambda d: ...` is a short function without a name that takes `d` and returns the expression after the colon.

```python run
import pandas as pd
import pandera.pandas as pa
original = pd.read_csv("data/raw/fremont_hourly.csv", parse_dates=["timestamp"])
suspect = original.drop(index=20)
absent = pa.Check(
    lambda d: pd.DatetimeIndex(original.timestamp).difference(d.timestamp).empty,
    name="absent", ignore_na=False)
for name, table in [("original", original), ("suspect", suspect)]:
    try:
        pa.DataFrameSchema(checks=absent).validate(table, lazy=True)
        print(name, "accepted")
    except pa.errors.SchemaErrors as error:
        print(name, "rejected by", error.failure_cases["check"].tolist())
```

Zero runs are harder, because the table can have gaps and repeated rows. The file already contains a helper, `zero_runs(d)`, that returns the first hour, the last hour and the length of every run. This small simulated table shows the idea: a new run starts after a nonzero count and after a gap in time.

```python run
import pandas as pd
trace = pd.DataFrame({
    "timestamp": pd.Timestamp("2025-01-01") + pd.to_timedelta([0,1,1,3,4,5,6], unit="h"),
    "total": [0,0,0,0,0,7,0]})
unique = trace.drop_duplicates().sort_values("timestamp").copy()
unique["gap"] = unique.timestamp.diff()
unique["boundary"] = unique.total.ne(0) | unique.gap.ne(pd.Timedelta(hours=1))
unique["run"] = unique.boundary.cumsum()
print(unique.to_string(index=False))
print(unique[unique.total.eq(0)].groupby("run").timestamp.agg(["min","max","size"]))
```

The repeated row at 01:00 counts once. Hour 02:00 is absent, so 03:00 starts a new run. The count of 7 ends that run.

Now edit `labs/lab3_contract.py`. Add this function above `checks`. It permits one exact interval, the known one, and no other.

```python title="labs/lab3_contract.py"
def no_new_zero_run(d):
    runs = zero_runs(d)
    known = (runs["min"].eq(pd.Timestamp("2026-11-13")) &
             runs["max"].eq(pd.Timestamp("2026-11-18 12:00")))
    return not ((runs["size"] >= 24) & ~known).any()
```

Then add these two entries to the dictionary that `checks` returns, below `duplicate`:

```python title="labs/lab3_contract.py"
        "absent": pa.Check(
            lambda d: pd.DatetimeIndex(original.timestamp).difference(d.timestamp).empty,
            name="absent", ignore_na=False),
        "zero_run": pa.Check(no_new_zero_run, name="zero_run", ignore_na=False),
```

:::exercise Write the last three checks
Add `negative`, `imbalance` and `partial_null` to the dictionary. Each function receives the table `d` and must return `True` for a good table. The list `COUNTS` holds the three column names. The original must pass, including its 30 rows with missing counts.
---solution---
```python title="labs/lab3_contract.py"
        "negative": pa.Check(
            lambda d: not d[COUNTS].lt(0).any().any(),
            name="negative", ignore_na=False),
        "imbalance": pa.Check(
            lambda d: d.dropna().eval("total == nb + sb").all(),
            name="imbalance", ignore_na=False),
        "partial_null": pa.Check(
            lambda d: d[COUNTS].isna().sum(axis=1).isin([0, 3]).all(),
            name="partial_null", ignore_na=False),
```
Missing values cause the mistakes here. `d[COUNTS].ge(0).all().all()` looks right, but a missing value is not at least 0, so the check rejects the original. Asking whether any count is below 0 avoids this. For the same reason, `imbalance` compares only complete rows. For `partial_null`, count the missing values in each row: 0 and 3 are permitted, 1 and 2 are not.
:::

### Test the contract

The option `--self-test` runs your checks on the original and on seven prepared tables, each with known damage.

```bash
uv run python labs/lab3_contract.py --self-test
```

The first line should be `baseline: []`, which means that the original is accepted. After each `expected:` the same class should appear in `detected:`. The last table has two defects, so two classes. The small tables printed between these lines are Pandera's own failure reports.

Now run the contract on your mystery file. It checks the original first, then your file. The second list should name the three planted classes.

```bash
uv run python labs/lab3_contract.py data/clean/mystery_3/sabotaged.csv
```

If you cannot find a mistake, compare your file with a complete solution in the course download. The solution also counts the damaged hours for each class.

```bash
uv run python ../course-download/reference/lab3_contract.py data/clean/mystery_3/sabotaged.csv
```

:::exercise Review a proposed check
Somebody proposes `d.total.eq(d.nb + d.sb).all()` for the `imbalance` check. Predict the result on the original, then test it. How would you repair it?
---solution---
```python run
import pandas as pd
original = pd.read_csv("data/raw/fremont_hourly.csv", parse_dates=["timestamp"])
print("all rows:", original.total.eq(original.nb + original.sb).all())
complete = original.dropna()
print("complete rows:", complete.total.eq(complete.nb + complete.sb).all())
print("rows left out:", len(original) - len(complete))
```
The proposed check rejects the original. A missing value is not equal to anything, not even to another missing value, so the 30 rows with missing counts fail. The repair compares complete rows only. It then says nothing about incomplete rows, which is why `partial_null` must be a separate check.
:::

:::exercise One defect, two rules
Give one row the counts -2, -1, -1. Which of the two rules, "the counts add up" and "no count is below 0", rejects it?
---solution---
```python run
import pandas as pd
small = pd.read_csv("data/raw/fremont_hourly.csv", nrows=5)
small.loc[0, ["total", "nb", "sb"]] = [-2, -1, -1]
print("counts add up:", small.total.eq(small.nb + small.sb).all())
print("no negative count:", not small[["total", "nb", "sb"]].lt(0).any().any())
```
Only the second rule rejects the row, because -2 = -1 + -1 is correct arithmetic. The two rules answer different questions. A table can satisfy one and break the other, so a contract needs both.
:::

:::quiz
A zero-run check counts all rows with `total = 0` and fails if there are 24 or more. Which test shows best that this is wrong?
- [ ] A table with one negative count. :: This tests the range of the values. It says nothing about how the check treats zeros.
- [x] A table with 30 separate zero hours, each between two positive counts. :: There is no run longer than one hour, so the table is good, but the check rejects it. This separates "many zeros" from "consecutive zeros".
- [ ] A table with 48 consecutive zero hours. :: The wrong check and the right check both reject this table, so the test cannot tell them apart.
- [ ] A table in which one row has all counts missing. :: Missing values are not zeros. Both versions ignore this row, so the result is the same.
:::

## What you should be able to do now {#done}

- Find repeated, absent, negative, inconsistent and partly missing rows with one query each, and find long runs of zeros.
- Explain why an unchanged row count does not show that a table is unchanged.
- Compare each finding with the original before you call it new damage.
- Turn a finding into a check that describes a kind of damage, and test that it rejects a bad table and accepts the original.
- Name damage that your contract cannot see. For example, if somebody doubles all three counts for a month, all six checks still pass.

## Optional challenges {#extension opt}

### Another number, or your own choice

Run the program with a second number and use only your contract. It should name three classes at once. You can also choose the classes yourself:

```bash
uv run python labs/lab3_sabotage.py absent imbalance partial_null
uv run python labs/lab3_contract.py data/clean/my_choice/sabotaged.csv
```

### Review a query from an AI

You ask an AI: "How many bicycles crossed the bridge in 2018?" It answers "1,050,829" and sends the query.

```python run
import duckdb
import pandas as pd
hourly = pd.read_csv("data/raw/fremont_hourly.csv", parse_dates=["timestamp"])
print(duckdb.sql("""
SELECT count(*) AS rows, sum(total) AS crossings
FROM hourly
WHERE timestamp BETWEEN '2018-01-01' AND '2018-12-31'
""").df())
```

:::exercise Is the number right?
How many rows should a year have if one row is one hour? Compare this with the output. Find the missing rows and repair the condition.
---solution---
A year of 365 days has $365\times24=8760$ hours, and the query returned 8,737 rows. So 23 rows are missing. The text `'2018-12-31'` becomes the moment 00:00 on that day. The first hour of 31 December is included, and the other 23 are not.

```python run
print(duckdb.sql("""
SELECT count(*) AS rows, sum(total) AS crossings
FROM hourly
WHERE timestamp >= '2018-01-01' AND timestamp < '2019-01-01'
""").df())
```

The difference is only 1,051 crossings, about 0.1%. Nobody would notice it in the answer. The number of rows shows it at once.
:::

### Let an agent review your contract

Commit your work first, so that you can undo the edits. Then start OpenCode in `bridge-lab` and give it this brief.

```prompt
Review labs/lab3_contract.py. It must detect six kinds of damage compared with
data/raw/fremont_hourly.csv: repeated hours, absent hours, negative counts,
total different from nb + sb, new runs of 24 or more zero hours, and rows with
only some counts missing. The zero run from 2026-11-13 00:00 to 2026-11-18 12:00
and rows with all counts missing are known and permitted.
Do not read or change data/raw or any lab3_answer.json file.
For each check, show one table that it must reject and one that it must accept.
Propose changes and explain them before you edit.
```

Read every proposed change, then run `--self-test` again. Reject a check that contains the particular timestamps of your mystery file, because it cannot find the same damage elsewhere.

### How often would a shorter limit give a false alarm?

The limit of 24 hours is a decision. A shorter limit finds short failures sooner, but it also reports quiet nights. Take the days before the known interval in November 2026, and count the days with a run of zeros at least as long as each limit. Here a run ends at midnight, which is simpler than the rule in your contract.

```python run
import pandas as pd
original = pd.read_csv("data/raw/fremont_hourly.csv", parse_dates=["timestamp"])
history = original[original.timestamp < "2026-11-13"]
def longest(s):
    zero = s.eq(0)
    return int(zero.groupby((~zero).cumsum()).sum().max())
maxima = history.groupby(history.timestamp.dt.normalize()).total.apply(longest)
for limit in [2, 4, 8, 24]:
    print(limit, "hours:", int(maxima.ge(limit).sum()), "of", len(maxima),
          "days, fraction", round(maxima.ge(limit).mean(), 5))
```

Choose a limit from the years up to 2020, then compute its fraction on the later years. The fraction estimates a false-alarm rate only if the sensor worked on those days and future days are similar. The data cannot confirm the first condition: some of the flagged days could be real failures.
