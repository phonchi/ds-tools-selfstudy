# Week 3

A table is an argument about the world. This week you will learn to read that argument, query the bridge snapshot with Structured Query Language (SQL), and test the assumptions that allow you to combine tables. Keep your project open and run the examples from its root. Afterwards, investigate missing measurements and write contracts that a computer can enforce. By the end you should be able to explain why an apparently reasonable precipitation total is wrong, and write a test that would catch the mistake before it reaches a report.

If you have never worked with a table in code, read [Tables from zero](numpy_pandas.html#tables-zero) first. It does a filter, a group and a match by hand on a class list of four students.

**If you have thirty minutes after the lectures**, reread [what a row means](#grain), [joining tables](#joins) and [the fan-out trap](#fanout). The sections marked *Optional* go beyond the lecture.

### What you still learn when an AI can do it

| Be able to do it yourself | Be able to read it | Give it to an AI |
|---|---|---|
| say what one row stands for | `SELECT`, `WHERE`, `GROUP BY`, `HAVING` | the exact grammar |
| predict the number of rows of a join | `JOIN` and `LEFT JOIN` | functions for dates and times |
| decide what an empty value means | a data contract | window functions |

**Why learn SQL if an AI writes it in seconds?** A wrong query usually does not stop with an error. It returns a number that looks fine. An AI can write the query, but it cannot know from your sentence what one row of *your* table stands for, how many rows you should expect, or whether an empty value means "nothing" or "not measured". You will read many more queries than you write. This chapter gives you enough SQL to read them, and the checks that show whether an answer means anything. You need not memorise the grammar.

## What does a row mean? {#grain mon}

Someone asks you how much rain fell in Seattle over the whole period of the data. You have two tables: the counts for every hour, and the weather for every day. You put the two tables together, add up the rain column and send the answer. The answer is 24 times too large, and nothing warns you. This section shows how that happens and gives you the words to describe it.

### By hand, on four rows

Start with a case small enough to check by eye. The numbers are invented. The first table has three rows, one for each of three hours of one morning. The second table has one row for that day: 4 mm of rain. "Precipitation" is rain and snow together, measured in millimetres (mm). The code only writes the two tables down. pandas is the Python library for tables, `pd.DataFrame` makes a table, and each `"name": [...]` inside it is one column.

```python run
import pandas as pd
tiny_hours = pd.DataFrame({"date": ["2026-06-01"] * 3,
                           "clock": [7, 8, 9],
                           "total": [120, 310, 280]})
tiny_weather = pd.DataFrame({"date": ["2026-06-01"], "precip_mm": [4.0]})
print(tiny_hours)
print(tiny_weather)
```

Now put the weather beside each count, by hand. Take the first hourly row and look for the weather row with the same date. There is one, so write its 4.0 beside the count 120. Do the same for the second and the third hourly row. You have written 4.0 three times, because the one weather row has three partners.

Add the columns of your result. The counts give $120 + 310 + 280 = 710$, which is right. The rain gives $4 + 4 + 4 = 12$ mm, and that is wrong: it rained 4 mm on that day. The code below does the same matching. In pandas the operation is called `merge`; `on="date"` names the column that must be equal.

```python run
tiny_joined = tiny_hours.merge(tiny_weather, on="date")
print(tiny_joined)
print("sum of counts:", tiny_joined.total.sum())
print("sum of rain after matching:", tiny_joined.precip_mm.sum())
print("sum of rain in the weather table:", tiny_weather.precip_mm.sum())
```

Each line of the result is correct. The mistake is in the sum: the rain value belongs to the day, and the matched table has one row for each hour.

### The same mistake on the real data

The project has helper functions that load the two real tables. `h` gets the hourly counts and `w` the daily weather. The hourly table has a column `timestamp` with date and time. The line with `assign` adds a column `date` that keeps only the day, so that there is a column to match on.

```python run
from src.bridge import load_hourly, load_weather, daily_totals
import pandas as pd
import numpy as np
import duckdb
h, w = load_hourly(), load_weather()
hour = h.assign(date=h.timestamp.dt.normalize())
j = hour.merge(w, on="date")
print("precipitation from joined table:", round(j.precip_mm.sum(), 1))
print("precipitation from weather table:", round(w.precip_mm.sum(), 1))
```

Both sums are positive, both use actual values from the snapshot, and both could be reproduced on a partner's computer. Only the second answers the question. The source variable is precipitation_sum, as recorded in the acquisition script. The first adds a daily measurement once for every hourly record of its day, exactly as in the small example. Before learning any more syntax, you need words for describing this mistake.

### Grain and key

The **grain** of a table is what one row stands for. In a class list one row stands for one student. In a list of exam results it may stand for one student in one course, and then the same student appears in several rows. A row in the hourly table stands for one labelled clock hour at the bridge. A row in the weather table stands for one date.

A **key** is a column, or a combination of columns, whose value is different in every row, so that it tells you exactly which row you mean. The student number is the key of a class list. A name looks like a key and is not one, because two students can have the same name. In the hourly table the timestamp is a candidate key, which means a column that could serve as the key. In the weather table the date is one. The column `date` that we added to the hourly table is useful for matching, but it cannot identify a row, because many hours share one date.

A **type** describes the kind of value a program can handle. A date can be ordered chronologically; a string can be ordered alphabetically. A count should be a nonnegative integer when observed, even if the software stores it as a floating point number to allow missing values. A **unit** tells you what the number measures. Precipitation is in millimetres, temperature in degrees Celsius, wind speed in kilometres per hour. A type check cannot tell whether a temperature supplied as a number is measured in Celsius or Fahrenheit.

```python run
print(h.head().to_string(index=False))
print(h.dtypes)
print("hourly shape:", h.shape, "weather shape:", w.shape)
print("duplicate timestamps:", h.timestamp.duplicated().sum())
print("duplicate dates:", w.date.duplicated().sum())
```

Do not infer the interpretation of a column only from its name. The city's description of the direction columns is inconsistent, so we use the names nb and sb. The source title refers to bicycles and scooters. A total is a count at a particular bridge, not a count of distinct people in Seattle. A person who crosses twice may contribute twice. If you use the table to estimate the number of individual commuters, even a perfectly functioning query cannot supply the missing identity information.

A data dictionary is a written agreement between the producer and the reader. Start yours with the following entries.

| Table | Grain | Candidate key | Measures |
|---|---|---|---|
| Hourly | Labelled local hour | timestamp | total, nb, sb, counts |
| Weather | Calendar date | date | tmax_c, tmin_c, precip_mm, wind_kmh |

An important distinction is between an observation and its label. The timestamp labels an interval. You must find out whether it is the beginning or end of the measurement before comparing it to a time stamped event from another sensor. For an aggregate by calendar date, the supplied label may be enough. For a question about the effect of a short rain shower, you would need a more precise account of the timing and how weather was measured.

Before merging any tables, write the grain of the intended output. If it is the same as the left table, ask whether the right key is unique. If you are building a table of daily totals, aggregate the count table first. The grain determines which arithmetic operations have a physical meaning. Adding counts over nonoverlapping intervals is sensible if all relevant measurements are present. Adding daily maximum temperatures is rarely useful. Averaging daily maximum temperatures answers a different question from averaging hourly temperatures.

:::quiz
Which column can identify an hourly row in this snapshot?
- [ ] total :: Different hours can have the same count, so a count does not point to one row. A key must have a different value in every row.
- [x] timestamp :: The check above found 0 duplicate timestamps. Each value points to exactly one row, as a student number points to one student.
- [ ] date :: One date is shared by all the hourly rows of that day. It is the column to match the weather on, but it cannot name a single row.
- [ ] nb :: It is a measurement. Two hours can have the same `nb` count, just as two students can have the same mark.
:::

:::quiz
A temperature column contains only finite floats. What does this establish?
- [ ] All temperatures are in Celsius. :: A float carries no unit: 68.0 is a valid float for a day in Fahrenheit too. The unit must come from the documentation of the source.
- [ ] The weather station worked. :: A faulty station can also write finite numbers, for example the same value every day. "Finite" only excludes missing and infinite entries.
- [ ] The daily maxima are correct. :: A wrong value of 21.5 is as finite as a right one. Correctness needs a comparison with the source or with a second instrument.
- [x] The values satisfy a representation constraint. :: The check looks only at how the values are stored: every entry is an ordinary number. It says nothing about the unit or the truth of the values.
:::

## First queries {#sql mon}

Later you will often be given data that does not arrive as a file. It sits in a database, and the way to ask for it is a query in SQL. A database is a program that stores tables and answers questions about them. The questions you ask in pandas can be asked in SQL too, and comparing the two answers is a check on both.

A **query** is one question written in SQL. Its answer is always a new table. DuckDB is a small database that runs inside Python. It can query a CSV (comma-separated values) file directly, or a pandas DataFrame that is already in your Python session. Open a connection and define a small helper `q` that sends a query and returns the answer as a table.

```python run noout
con = duckdb.connect()
def q(sql):
    return con.sql(sql).df()
```

### Four words on six rows

A query is built from a few fixed words. Meet four of them on an invented table of six rows: three morning hours on a Monday and on a Tuesday. One count is missing.

```python run
small = pd.DataFrame({"weekday": ["Mon", "Mon", "Mon", "Tue", "Tue", "Tue"],
                      "clock":   [7, 8, 9, 7, 8, 9],
                      "total":   [120, 310, None, 90, 0, 150]})
print(small)
```

pandas prints the missing count as `NaN`. SQL calls it **NULL**. A NULL is an unanswered question on an exam sheet: nobody wrote anything. It is not a score of zero. The comparison breaks in one place: two blank answers on a sheet look the same, but SQL does not treat two NULLs as equal, and the condition `NULL = NULL` is not true. The Tuesday 08:00 row is different: there the counter answered, and the answer was 0.

**FROM** names the table that the rows come from. **SELECT** names the columns that you want to see.

```python run
print(q("SELECT weekday, clock FROM small"))
```

All six rows are returned, with two of the three columns. `SELECT *` would return every column.

**WHERE** keeps the rows for which a condition is true. Which rows have a count above 100? By hand: 120 yes, 310 yes, the unanswered one cannot be decided, 90 no, 0 no, 150 yes.

```python run
print(q("SELECT weekday, clock, total FROM small WHERE total > 100"))
```

Three rows are left. The row with the NULL is not among them. Is an unanswered question greater than 100? Nobody can say, so the answer is "unknown", and WHERE keeps a row only when the answer is "true". To ask whether a value is there at all, SQL has the special forms `total IS NULL` and `total IS NOT NULL`.

**COUNT(\*)** counts rows. **COUNT(total)** counts the rows in which `total` has a value. SUM and AVG (average) also skip a NULL. By hand: six rows, five counts, a sum of $120 + 310 + 90 + 0 + 150 = 670$, and an average of $670 / 5 = 134$. The average divides by 5, not by 6.

```python run
print(q("""
SELECT count(*) AS n_rows, count(total) AS n_counts,
       sum(total) AS recorded, avg(total) AS mean
FROM small
"""))
```

The word AS gives a column of the answer a name. The six rows have become one row. Functions that turn many rows into one value, such as COUNT, SUM and AVG, are called **aggregate functions**.

**GROUP BY** puts the rows that share a value together and returns one row for each set. By hand, with the sets Monday and Tuesday: Monday has three rows, two counts and the sum $120 + 310 = 430$. Tuesday has three rows, three counts and the sum $90 + 0 + 150 = 240$.

```python run
print(q("""
SELECT weekday, count(*) AS n_rows, count(total) AS n_counts, sum(total) AS recorded
FROM small
GROUP BY weekday
ORDER BY weekday
"""))
```

The grain has changed. One row of the answer stands for a day, not for an hour, and the single hours cannot be recovered from it. ORDER BY sorts the answer. SQL does not care about capital letters in its own words: `count` and `COUNT` are the same.

### The real table

Now ask the real data. The first query reads the file itself and the second reads the table `h` from the Python session.

```python run
print(q("SELECT * FROM 'data/raw/fremont_hourly.csv' ORDER BY timestamp LIMIT 5"))
print(q("SELECT count(*) AS n FROM h"))
```

The expression after FROM identifies a source table. The expression after SELECT says which columns to return. The star means all columns. LIMIT restricts the number of returned rows. This is useful when inspecting a large table. ORDER BY specifies the order. Without an explicit order you should not interpret the first result as the earliest observation.

There are different ways to answer a question. In pandas you usually construct a series of transformations on objects. In SQL you describe the result you want and the database decides how to execute the query. Both approaches can filter rows, select columns, aggregate values and combine tables. Neither automatically guards against a misunderstood measurement.

Consider a question that needs a row filter. Which observations in the snapshot have the highest total? You need to choose what to do with ties. Sorting by count and then by timestamp gives a deterministic order among equal counts.

::::tabs
== SQL
```python run
print(q("""
SELECT timestamp, total
FROM h
WHERE total IS NOT NULL
ORDER BY total DESC, timestamp
LIMIT 5
"""))
```
== pandas
```python run
print(h.loc[h.total.notna(), ["timestamp", "total"]]
      .sort_values(["total", "timestamp"], ascending=[False, True])
      .head().to_string(index=False))
```
::::

WHERE keeps rows for which a condition is true. DESC requests decreasing order. ASC, the default, requests increasing order. A comparison uses a single equals sign in SQL; Python uses a double equals sign. In SQL, text literals normally use single quotes, while double quotes delimit identifiers. When part of a query comes from outside, for example from text that a user typed, do not paste that text into the query string. Use parameter binding: the query contains a placeholder, and the value is passed to the connection separately, so the text cannot change the meaning of the query.

A useful habit is to write a SELECT with only the columns you actually need. If you ask for all columns from a wide table, you may hide a unit mistake among unrelated values. A small output is easier to inspect. Keep the key in the output while debugging so that you can trace a suspicious value to the original record. Later you can drop the key if your result is an aggregate.

### Aggregation changes the grain

Suppose you want mean traffic by clock hour. Each hour of the day now has many observations across different dates. GROUP BY partitions the input into groups that share a value. An aggregate function reduces a group to a summary. For example, AVG divides the sum of the observed values by the number of observed values. GROUP BY does not preserve the rows of the input. In the query below, `hour(timestamp)` takes the hour of the day, a number from 0 to 23, out of a timestamp, and `round(x, 2)` rounds to two decimal places.

::::tabs
== SQL
```python run
print(q("""
SELECT hour(timestamp) AS clock_hour,
       count(total) AS observed, round(avg(total), 2) AS mean_total
FROM h
GROUP BY clock_hour
ORDER BY clock_hour
"""))
```
== pandas
```python run
print(h.groupby(h.timestamp.dt.hour).total
      .agg(["count", "mean"]).round(2))
```
::::

The mean is taken over observed labelled hours at each clock hour. It describes the sample. A busy summer hour and a quiet winter hour each contribute a value to the same group. The result may be a poor prediction for a particular Monday. The table answers the question you asked, which may differ from the question you intended.

HAVING filters groups after the aggregates have been calculated. WHERE filters individual observations before grouping. Suppose you want days whose recorded sum exceeds a chosen threshold. You cannot put SUM(total) in WHERE, because the sum has not been defined for a day yet. Two new forms appear in the query: `CAST(timestamp AS DATE)` converts a timestamp to its date, and `DATE '2025-01-01'` writes a date as a value.

```python run
print(q("""
SELECT CAST(timestamp AS DATE) AS day, sum(total) AS recorded
FROM h
WHERE timestamp >= DATE '2025-01-01' AND timestamp < DATE '2026-01-01'
GROUP BY day
HAVING sum(total) > 5000
ORDER BY recorded DESC, day
LIMIT 5
"""))
```

The dates delimit a full calendar year without relying on a last second of the last day. The threshold is a choice for this example. It does not have a scientific interpretation unless you supply one. Notice that the result uses the recorded sum. If a busy hour is missing, even a day with a large recorded sum might have more traffic than reported.

:::widget w3-order Read a query in logical order
Change the row threshold, then advance through the simulated WHERE and HAVING stages to see which groups survive.
:::

The logical order is FROM (and JOIN), WHERE, GROUP BY, HAVING, SELECT, ORDER BY, LIMIT. A database may use a different physical execution plan that gives equivalent results. Think of this logical sequence as a way of reasoning about which values exist when each clause is applied. Window calculations, which you will meet in [Queries across time](#windows), are evaluated after grouping and HAVING and before the final ordering. A filter on a window result can be put in an outer query.

:::predict If you apply WHERE total > 0 before calculating an average, what population does the result describe?
It is the mean for observed positive counts. It excludes zero counts and missing values. If zero counts were genuine measurements, the result is a conditional mean, that is, a mean over the rows that satisfy a condition. It cannot represent an arbitrary hour.
:::

:::quiz
Which clause should test a group's sum?
- [x] HAVING :: HAVING runs after GROUP BY, when every group has its sum. The query above used `HAVING sum(total) > 5000` to keep only the busy days.
- [ ] WHERE :: WHERE looks at one input row at a time, before any group exists, so there is no sum to test. DuckDB answers with the error "WHERE clause cannot contain aggregates".
- [ ] FROM :: FROM only names the table that the rows come from. It tests nothing.
- [ ] ORDER BY :: ORDER BY sorts the groups that remain. Sorting by the sum puts the large groups first, but it removes none.
:::

:::quiz
What does SELECT with LIMIT and no ORDER BY promise?
- [ ] Earliest timestamps. :: Without ORDER BY the database may return the rows in any order. They may be the earliest ones today and other ones after the file is rewritten. Add `ORDER BY timestamp`.
- [ ] Largest counts. :: LIMIT counts rows and compares no values. For the largest counts, sort first with `ORDER BY total DESC`.
- [x] At most the requested number of rows. :: `LIMIT 5` promises five rows or fewer and nothing about which ones. Add ORDER BY to make the answer repeatable.
- [ ] A random sample. :: An order that is not specified is not a random order. The database returns whatever is quickest, which is often the beginning of the file. Conclusions from such rows do not hold for the other years.
:::

:::exercise Check the maximum without sorting
Find the greatest observed total using SQL. Confirm it with pandas.
---solution---
```python run
print(q("SELECT max(total) AS maximum FROM h"))
print(h.total.max())
```
The aggregate answers the question of value. To find all timestamps that attained it, filter against that value.
:::

## Missing values and logic {#null mon}

You want to find the hours without a measurement. A natural idea is to ask for all hours whose count is not above zero. The query runs and returns many rows, and not one of them is an hour without a measurement. No warning appears.

```python run
print(q("SELECT count(*) AS n FROM h WHERE NOT (total > 0)"))
print(q("SELECT count(*) AS n FROM h WHERE total = 0"))
print(q("SELECT count(*) AS n FROM h WHERE total IS NULL"))
```

The first two numbers are equal: the query found exactly the hours with a recorded zero. The hours without a count are found only by the third query.

SQL calls a value that is not there NULL. A NULL is an unanswered question, not a score of zero, and not an empty text. As you saw in the first queries, even the condition NULL = NULL is not true. Its answer is unknown, because two values that nobody knows may or may not be equal. So SQL uses three-valued logic: true, false and unknown. A condition that is tested on each row is called a **predicate**. WHERE keeps a row only when the predicate is true. Unknown is not enough.

Here is why the difference matters for arithmetic. A counter records 10, then 0, then nothing. Is the average 5 or 3.33? It depends on what the blank means.

```python run
print(q("""
SELECT count(*) AS n_rows, count(x) AS n_values,
       round(avg(x), 2) AS mean_of_values,
       round(avg(coalesce(x, 0)), 2) AS mean_with_zero
FROM (VALUES (10), (0), (NULL)) AS t(x)
"""))
```

The line with VALUES writes a small table of three rows into the query and gives it the name `t` with one column `x`. AVG skips the NULL and divides by 2. The function `coalesce(x, 0)` replaces a NULL by 0, and then the average divides by 3. The first number says "the mean of the hours we measured". The second claims that nobody crossed in the third hour, which nobody measured. Now the same counts on the real table.

```python run
print(q("""
SELECT count(*) AS rows, count(total) AS measured,
       round(avg(total), 3) AS mean,
       sum(total) AS recorded
FROM h
"""))
print(q("SELECT count(*) AS n, count(total) AS measured, sum(total) AS s, avg(total) AS a FROM h WHERE total IS NULL"))
```

COUNT(*) counts rows. COUNT(total) counts non-NULL total values. AVG(total) ignores missing values; the denominator is COUNT(total). SUM(total) over an all-NULL group returns NULL. This matters because a day whose measurements are all absent has no observed sum to report as a measurement of traffic. Pandas sum by default may give zero in this case. Use sum(min_count=1) to preserve a missing result when all entries are absent.

A comparison with a NULL value returns unknown, even if the comparison is a negative one. The expression NOT (total > 0) does not select the missing measurements. The negation of unknown remains unknown. Use IS NULL and IS NOT NULL to ask explicitly whether a value is present. In conjunctions, false AND unknown is false, while true AND unknown is unknown. In disjunctions, true OR unknown is true, while false OR unknown is unknown. These rules let the known part of the expression decide when possible.

:::widget w3-logic What happens to unknown?
Choose UNKNOWN as the second operand and switch from AND to OR. Follow TRUE through the predicate to see WHERE switch from dropping to keeping the simulated row.
:::

Here is a particularly dangerous trap. Imagine a list of excluded identifiers from a second table. One of its identifiers is missing. NOT IN asks whether the input is unequal to every element of the list. With a parenthesised SQL value list or a single-column subquery, an unmatched value yields unknown if the excluded values contain NULL. DuckDB also supports bracketed lists, whose membership semantics differ. Compare the two expressions below.

```python run
print(q("SELECT 1 NOT IN (2,NULL) AS tuple_test, 1 NOT IN [2,NULL] AS list_test"))
print(q("""
SELECT label, label NOT IN (2, NULL) AS keep
FROM (VALUES (1), (2), (3)) AS t(label)
"""))
print(q("""
SELECT label FROM (VALUES (1), (2), (3)) AS t(label)
WHERE label NOT IN (2, NULL)
"""))
```

This tiny invented example has a precise analogue in a large research table. Imagine finding students who have not submitted an assignment by excluding identifiers in a submission file. An unknown identifier in the submission file could make the query return no students at all. A blank result may look like excellent news. Ask first whether the excluded key can contain NULL. Prefer NOT EXISTS with an explicit matching condition if you want rows for which no matching row exists. In the query below, WITH gives names to two small tables that are written inside the query.

```python run
print(q("""
WITH wanted(id) AS (VALUES (1), (2), (3)),
     excluded(id) AS (VALUES (2), (NULL))
SELECT id FROM wanted w
WHERE NOT EXISTS (SELECT 1 FROM excluded e WHERE e.id = w.id)
ORDER BY id
"""))
```

Notice the meaning of the correction. It keeps an identifier if there is no known equal identifier in the excluded table. If some submission actually belongs to that identifier but the identifier was lost, you still lack information. The query expresses absence of a match, not proof about the world.

:::quiz
Which expression selects missing counts?
- [ ] total = NULL :: A comparison with NULL has the answer unknown, even in a row whose total is NULL. WHERE keeps only true rows, so this query returns no rows at all.
- [ ] total != 0 :: For a missing count the question "is it different from zero?" has the answer unknown, so the row is dropped. You get the hours with a positive count.
- [ ] NOT total = 0 :: `total = 0` is unknown for a missing count, and NOT unknown is still unknown. The result is the same as for `total != 0`.
- [x] total IS NULL :: IS NULL asks whether a value is there. Its answer is always true or false, never unknown. On this file it returns the 30 rows without a count.
:::

:::quiz
What denominator does AVG(total) use?
- [ ] All labelled rows. :: That number is COUNT(\*). AVG skips NULL, so the 30 hours without a count are not in the denominator.
- [x] Rows with an observed total. :: AVG divides by COUNT(total). A recorded zero is a value and is included. A NULL is not.
- [ ] Positive rows only. :: A recorded zero is a measurement and stays in the average. Only NULL is skipped. To leave out the zeros you would need a WHERE condition, and you would have to report it.
- [ ] Distinct counts. :: Every row with a value counts, also when many hours have the same value. Only `AVG(DISTINCT total)` would use each value once.
:::

:::exercise Count absent measurements by year
Find which years contain missing counts. Include a denominator for each year represented.
---solution---
```python run
print(q("""
SELECT year(timestamp) AS yr, count(*) AS slots,
       count(*) - count(total) AS missing
FROM h GROUP BY yr ORDER BY yr
"""))
```
A count of missing rows alone cannot describe a proportion when observation windows differ.
:::

## Joining tables {#joins mon}

The counts are in one table and the weather is in another. To ask whether rain matters, each count needs the weather of its day beside it. You also need to be sure that every hour found exactly one weather row. If some hours find none, or find two, your sums change and nothing warns you.

A **join** puts the rows of two tables side by side when they satisfy a condition, usually that a key is equal. It is what you do when you match two class lists by student number.

### One output row for each matching pair

The rule to remember is this: a join returns one row for each pair of rows that match. It does not return one row for each row of the first table. Take two rows for Monday in the first table and three notes about Monday in the second. Every one of the two rows matches every one of the three, so there are $2 \times 3 = 6$ pairs.

```python run
pairs = q("""
WITH slots(weekday, clock) AS (VALUES ('Mon', 7), ('Mon', 8)),
     notes(weekday, note) AS (VALUES ('Mon', 'rain'), ('Mon', 'wind'), ('Mon', 'fog'))
SELECT slots.weekday, slots.clock, notes.note
FROM slots INNER JOIN notes ON slots.weekday = notes.weekday
ORDER BY slots.clock, notes.note
""")
print(pairs)
print("rows:", len(pairs))
```

As before, the part beginning with WITH writes two small tables into the query, so that you can see all the input. ON gives the condition for a match. The form `slots.weekday` means "the column `weekday` of the table `slots`"; you need it because both tables have a column of that name. In a class list, the same thing happens when a student has two phone numbers: the student appears twice after the match.

### Weather beside each hour

Now attach the weather to each hour of the real data. The date taken from the timestamp must equal the date in the weather table. The CAST on both sides makes sure that two dates are compared, not a timestamp and a date. Check also that both tables mean the same calendar day by "date".

```python run
print(q("""
SELECT h.timestamp, h.total, w.precip_mm
FROM h INNER JOIN w
ON CAST(h.timestamp AS DATE) = CAST(w.date AS DATE)
ORDER BY h.timestamp LIMIT 5
"""))
```

An inner join emits a row for every pair that matches. If there is no matching weather record, the hourly row disappears. A left join keeps every left row, inserting NULL on the right for unmatched rows. An anti join returns the left rows for which no matching right row exists. You can use an anti join as a diagnostic before deciding how to treat unmatched rows.

```python run
print(q("""
SELECT count(*) AS unmatched
FROM hour ANTI JOIN w ON hour.date = w.date
"""))
print(q("""
SELECT count(*) AS rows, count(w.precip_mm) AS weather_present
FROM hour LEFT JOIN w ON hour.date = w.date
"""))
```

A join is a relation between rows, not a lookup that guarantees one answer. With a unique right key, each left row can match at most one right row. Without that property a left row can produce multiple output rows. Two duplicate rows with identical weather values can still cause this problem, even if the output looks consistent at first glance.

:::widget w3-join Follow each matching pair
Toggle a duplicate weather key and step through the simulated left join to see how many matching pairs it creates.
:::

### Assert the cardinality

Cardinality describes how many rows on either side may match. For this enrichment from hourly to daily weather the relationship is many to one. A daily to daily merge should be one to one if both tables contain one row per date. You can ask pandas to enforce this agreement using validate.

```python run
checked = hour.merge(w, on="date", how="left", validate="many_to_one", indicator=True)
assert len(checked) == len(hour)
assert checked["_merge"].eq("both").all()
print(checked["_merge"].value_counts())
```

The row count alone is insufficient for an inner join. One unmatched row lost and one duplicated match gained can cancel. The right key also needs a uniqueness check. For a left join, a row count equality with a unique right key establishes that there was no fan-out, but the match indicator is still necessary for coverage. In pandas, missing keys can match each other during a merge; SQL equality does not match two NULL keys. Reject missing keys before comparing the tools.

```python run fail
bad_weather = pd.concat([w, w.iloc[:1]], ignore_index=True)
hour.merge(bad_weather, on="date", validate="many_to_one")
```

The exception is good evidence. It names the violated relationship. You should stop and inspect the duplicated right key. Dropping the first or last row arbitrarily is dangerous when the duplicate records disagree. A repeated import of the same observation is a different problem from two observations that happen to use the same date.

:::quiz
What does a left anti join return?
- [ ] All right rows. :: An anti join returns rows of the left table only. No column of the right table appears in its answer.
- [ ] All matches. :: Matching pairs are what an inner join returns. The anti join returns the opposite: the left rows that found no partner.
- [x] Left rows with no match. :: The query above returned 0 unmatched rows. That shows that every hourly row has a weather row for its date.
- [ ] Rows whose measures are zero. :: A join compares keys, here the dates. The value of a count plays no part, so an hour with the count 0 and a weather row is not returned.
:::

:::quiz
An inner join has the same number of rows as its left input. What follows?
- [ ] Every left key matched exactly once. :: One left row that is lost and another that matches twice give the same number of rows. Check unmatched keys and duplicate keys separately.
- [x] The output cardinality equals the input cardinality. :: Equal counts show only that the two numbers of rows are equal. Whether each row matched once needs an anti join and a uniqueness check of the right key.
- [ ] There are no NULLs. :: A join matches keys and copies the other columns as they are. A NULL count passes through a join unchanged.
- [ ] There are no duplicated right keys. :: A duplicated right key that no left row uses adds no row, and one that is used can be hidden by a lost row. Test with `GROUP BY key HAVING count(*) > 1`.
:::

## The fan-out trap {#fanout mon}

Return to the first precipitation calculation. It ran without an error and gave a total that is many times too large, and nothing in the output marked it as wrong. This is the class list with phone numbers again: a student with two phone numbers appears twice after the match, and a sum of marks counts that student twice. When one row is copied because its key matches several rows of the other table, the copying is called **fan-out**.

Every date in the snapshot has the same number of labelled hourly rows. Therefore the daily precipitation appears that many times in the joined result. Precipitation summed at hourly grain has no interpretation as total precipitation unless you have independently apportioned it to hourly intervals. Dividing daily precipitation evenly across hours assumes a constant rate throughout a day, which the observations do not establish.

```python run
print(q("""
SELECT min(n) AS min_slots, max(n) AS max_slots
FROM (SELECT date, count(*) AS n FROM hour GROUP BY date)
"""))
print("inflation:", round(j.precip_mm.sum() / w.precip_mm.sum(), 3))
day = daily_totals(h)
daily = day.merge(w, on="date", validate="one_to_one")
print("daily precipitation:", round(daily.precip_mm.sum(), 1))
```

The output proves the factor of multiplication for this snapshot. The general formula is more useful than the factor. Let $r_d$ be the precipitation for date $d$ and $n_d$ the number of joined rows for that date. Summing the precipitation after the join produces

$$
\sum_d n_d r_d.
$$

The desired daily total over matching dates is $\sum_d r_d$. If the multiplicity is constant, division by that common value repairs the numerical total. If multiplicities vary, division by an average multiplicity is generally incorrect. The safe operation is to use the weather grain directly, or reduce the count table to days before matching.

:::widget w3-fanout How many times did you add the precipitation?
Change the number of simulated hourly rows on the wetter day and observe how the copies change the weighted mean precipitation.
:::

Averages can be more deceptive because they may appear unaffected. The mean of a daily measure after joining equals

$$
\frac{\sum_d n_d r_d}{\sum_d n_d}
$$

when every daily value is observed. This is a weighted mean with weights equal to the number of joined rows. In the full snapshot the weights are equal, so the daily precipitation mean agrees with the joined mean. If you remove hours with missing measurements, filter to busy hours, or have unequal numbers of records per date, the weights change. A question about weather on a randomly selected day differs from one about weather on a randomly selected recorded busy hour.

```python run
print("day mean precipitation:", round(w.precip_mm.mean(), 4))
print("joined mean precipitation:", round(j.precip_mm.mean(), 4))
print("positive count mean precipitation:", round(j.loc[j.total > 0, "precip_mm"].mean(), 4))
```

The last output is weighted by the number of positive observed count hours on each date. It gives more influence to dates with more qualifying hours. The calculation is appropriate if the target is expected daily precipitation for a randomly selected positive count hour. It is inappropriate if your target is the mean precipitation over all calendar dates.

Do not use SUM(DISTINCT precip_mm) as a repair. DISTINCT removes repeated values regardless of their dates. If several dates have exactly the same precipitation, they all deserve a contribution. A key identifies observations; a measure does not.

:::predict Two days with precipitation have the same recorded precipitation. What happens if you sum distinct precipitation values?
Only one value contributes. It undercounts even in the original daily table. Deduplicate on keys after checking that the repeated values agree, or use the original daily table.
:::

:::quiz
How should you compute total daily precipitation for dates in both tables?
- [ ] SUM(DISTINCT precip_mm) :: DISTINCT removes equal values, not equal dates. Two different days with 2.5 mm each would be counted once, so the total would be too small.
- [ ] SUM over the hourly join :: Each daily value appears once for every hourly row of its date. The output above shows 24 rows for every date and a total that is 24 times too large.
- [ ] Divide by the number of columns :: The copies come from the number of matching rows for each date. The number of columns has nothing to do with it.
- [x] Join unique dates to unique daily weather, then sum. :: With one row for each date on both sides, the rain of each day enters the sum once. `validate="one_to_one"` in the code above makes pandas check this.
:::

:::exercise Inspect the weights of a filtered join
Keep only hours where the recorded total exceeds a chosen threshold. Compare the joined mean precipitation with the mean across dates represented in that filtered join.
---solution---
```python run
busy = j[j.total > 500]
print("hour-weighted:", round(busy.precip_mm.mean(), 3))
print("date-weighted:", round(busy.drop_duplicates("date").precip_mm.mean(), 3))
```
The daily values are identical within date because the original right key was unique. Removing repeated dates is justified in this particular output. Neither mean is a causal effect of precipitation on traffic.
:::

## Queries across time {#windows opt}

Know that this tool exists and how to check its result. You can leave the grammar to an AI.

You want to compare today's count with yesterday's count. A group aggregate reduces the number of rows. A window function calculates a value using related rows while keeping the current row. First construct the daily series with a common table expression (CTE), a named temporary result inside a query. Then use LAG to retrieve the previous row in the specified order.

```python run
print(q("""
WITH days AS (
    SELECT CAST(timestamp AS DATE) AS date, sum(total) AS total
    FROM h GROUP BY date
)
SELECT date, total,
       LAG(total) OVER (ORDER BY date) AS previous,
       round(avg(total) OVER (
           ORDER BY date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
       ), 1) AS rolling_mean
FROM days ORDER BY date LIMIT 10
"""))
```

The OVER clause defines which order and which rows the function can see. LAG at the beginning of the series has no previous row, so the result is missing. The average shown uses the current row and up to six preceding rows. At the beginning there are fewer rows available. With one row for every consecutive calendar date, a full frame is a seven-day trailing average. If dates are absent, seven rows may span more than seven days.

A trailing average is useful for reducing the visual effect of alternating work days and rest days. But a smooth line can hide a sudden failure. Each measurement enters several successive windows, so the resulting points share information and are not independent observations. A zero run affects the rolling average even after the run ends, until the zeros have left the frame. If the zeros are not true traffic counts, the smoothed line is also affected.

```python run
ordered = day.sort_values("date")
print(ordered.assign(previous=ordered.total.shift(),
                     rolling=ordered.total.rolling(7, min_periods=1).mean())
      .head(10).round(1).to_string(index=False))
```

If you filter to a date range before computing the window, records outside that range cannot contribute. If you want a complete trailing average for the first date you display, compute the average on the full series in a CTE and filter in an outer query. To require a complete observed window, compute COUNT(total) over the same frame and retain an average only when the frame has the required number of observed rows. A count of daily totals alone does not ensure each day was fully measured.

::::tabs
== Filter first
```python run
print(q("""
SELECT date, total, round(avg(total) OVER (
    ORDER BY date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 1) AS mean
FROM day WHERE date = DATE '2012-10-09'
"""))
```
== Window first
```python run
print(q("""
WITH windows AS (
 SELECT date, total,
   round(avg(total) OVER recent_days, 1) AS mean,
   count(total) OVER recent_days AS observed_days
 FROM day
 WINDOW recent_days AS (ORDER BY date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)
)
SELECT * FROM windows
WHERE date = DATE '2012-10-09' AND observed_days = 7
"""))
```
::::

The first query sees only the displayed date. The second uses the preceding dates as well. Requiring a count of seven observed daily totals ensures a full measured daily window on a complete date grid. Each daily total can still omit an hourly measurement; inspect hours_missing and distinguish structural clock placeholders before claiming complete physical coverage.

CASE is a conditional expression that works inside a SELECT. It can categorise days for a comparison, without modifying the input. Here a missing daily total is kept separate from categories based on recorded values.

```python run
print(q("""
SELECT CASE WHEN total IS NULL THEN 'missing'
            WHEN total = 0 THEN 'zero'
            WHEN total < 1000 THEN 'low'
            ELSE 'other' END AS band,
       count(*) AS days
FROM day GROUP BY band ORDER BY band
"""))
```

The order of WHEN clauses matters because the first true condition supplies the result. If you put the low threshold before the zero case, zero values would belong to the low category. If you put the missing condition last after an unconditional ELSE, the syntax is invalid. Separate categories let you inspect the distribution of the measurements, but the threshold is an analyst's decision and deserves an explanation.

:::quiz
Does LAG(total) necessarily give the previous calendar day's total?
- [ ] Yes, because the column is named date. :: A name promises nothing. If 3 May were absent from the table, the row before 4 May would be 2 May, and LAG would return that total.
- [ ] Yes, if total is numeric. :: The type of `total` says nothing about the spacing of the dates. LAG takes the row before, however many days lie between.
- [x] Only if the ordering and row spacing support that interpretation. :: LAG takes the previous row in the stated order. That row is yesterday only if every date occurs exactly once and none is absent, so check that first.
- [ ] No, it always uses the following row. :: LAG looks backwards. The function for the following row is LEAD.
:::

:::exercise Daily changes
Use a CTE to find the most negative observed difference between successive daily totals. Keep the dates and both measurements.
---solution---
```python run
print(q("""
WITH pairs AS (
 SELECT date, total, lag(total) OVER (ORDER BY date) AS prev FROM day
)
SELECT date, total, prev, total-prev AS change
FROM pairs WHERE prev IS NOT NULL AND total IS NOT NULL
ORDER BY change, date LIMIT 5
"""))
```
These are changes in the recorded values. A sharp fall could reflect measurement failure, a holiday, or a real change in traffic. Inspect the raw hourly values around each date.
:::

## Missing hours and clocks {#missing wed}

Suppose the counter was out of order for some hours. Did nobody cross, was the value lost, or is the whole row absent from the file? The three cases need three different checks, and a sum hides which one you have. A query that reports "no missing counts" cannot see an hour whose row is not there.

The hourly table is a grid of labels. A missing value means that a row exists but its measurement is unknown. An absent row means the expected label is missing. A zero means a numeric value is present. These require different diagnostics. A row count alone cannot identify measurement absence, and a NULL test cannot identify absent timestamps.

```python run
import json
from pathlib import Path
meta = json.loads(Path("data/raw/SNAPSHOT.json").read_text())
expected = pd.date_range(meta["start"],
                         pd.Timestamp(meta["end"]) + pd.Timedelta(hours=23), freq="h")
print("absent labels:", len(expected.difference(h.timestamp)))
print("unexpected labels:", len(pd.DatetimeIndex(h.timestamp).difference(expected)))
print("absent after trimming endpoints:", len(expected.difference(h.timestamp.iloc[1:-1])))
print(h[h.total.isna()].timestamp.to_string(index=False))
```

The rows with missing measurements include the March placeholders and other intervals. The expected endpoints come from snapshot metadata. Using observed minimum and maximum timestamps would test only internal gaps and would miss deleted endpoints. The spring transition in Seattle skips the local hour labelled 02:00. An ordinary local day spans twenty-four hours, a spring transition day twenty-three and an autumn transition day twenty-five. You can calculate these durations by constructing midnight boundaries in the local zone and converting them to Coordinated Universal Time (UTC).

```python run
for date in ["2026-03-08", "2026-11-01"]:
    start = pd.Timestamp(date)
    end = start + pd.Timedelta(days=1)
    elapsed = end.tz_localize("America/Los_Angeles") - start.tz_localize("America/Los_Angeles")
    rows = h[h.timestamp.dt.normalize().eq(start)]
    print(date, "elapsed hours", elapsed / pd.Timedelta(hours=1),
          "labels", len(rows), "observed", rows.total.count())
print(h[h.timestamp.between("2026-11-01", "2026-11-01 04:00")].to_string(index=False))
```

On the autumn transition the clock repeats an hour. The snapshot has twenty-four rows even then, with a single label for the repeated hour. The file does not tell us whether the two real intervals were combined, one was omitted, or another convention was used. A naive local timestamp carries no UTC offset and cannot identify which occurrence of a repeated clock time it denotes. You cannot recover that information by relabelling a naive timestamp as UTC. That would assert a different time convention.

When you match external data, convert times to a common convention using their known source zones. If you need physical durations, calculate them from instants with offsets or from UTC. If you need calendar-day groups, convert to the appropriate local zone before extracting the date. The two operations answer different questions. A calendar day is a social convention, whereas an elapsed duration is a measure of time.

### Why is a measurement missing?

Statisticians distinguish three mechanisms for missing data. Let $R$ indicate that a measurement is observed. Missing completely at random (MCAR) means the probability of observation does not depend on observed or unobserved data. An independent random failure of a recorder could have this property if its chance of failure were unrelated to traffic, weather, time and all other relevant variables. Merely seeing scattered missing rows cannot establish that independence.

Missing at random (MAR) means that, conditional on the relevant observed information, the probability of missingness does not depend on the missing values. For instance, suppose the counter fails more often during precipitation, the precipitation is fully observed, and within each observed combination of relevant weather and time variables, the chance of failure does not depend on the unrecorded traffic. Then a model conditional on those variables might support inference about the missing observations. You would still need assumptions about the traffic model and adequate observed data for those conditions.

Missing not at random (MNAR) means missingness depends on the unavailable measurement even after accounting for observed information. Imagine a sensor that fails specifically when the true traffic rate exceeds its capacity. The busiest hours could be preferentially missing. A model fitted to observed hours alone might underestimate traffic even within the same weather and time groups.

These are assumptions about the process that produced the data, not labels you can determine from a histogram. The March placeholder is structurally different: there is no physical interval to measure. To impute is to fill a missing entry with a chosen value. Do not impute imaginary traffic into a nonexistent hour. The other gaps are consistent with sensor failures but their cause cannot be determined by this table alone.

### Dropping and filling

```python run
print("missing:", h.total.isna().sum())
print("observed mean:", round(h.total.mean(), 5))
print("zero-filled mean:", round(h.total.fillna(0).mean(), 5))
print("observed sum:", h.total.sum())
print("zero-filled sum:", h.total.fillna(0).sum())
```

Dropping missing counts changes which observations are represented. Filling with zero keeps the labels but supplies a measurement that was not made. The sums agree numerically because adding zeros does not change a sum. The means differ because the denominator changes. Neither method can tell how many crossings occurred during missing real intervals.

A more informative daily summary carries the number of measured hours along with the recorded sum. If you use complete observed days only, you exclude certain days systematically, including the spring transition dates unless you model the structural absence separately. If you divide by observed hours and multiply by the expected hours, you assume missing hours have the same average as the observed ones that day. A missing rush hour can make this assumption very poor.

```python run
gap = day[day.hours_missing.gt(0)]
print(gap.assign(scaled=gap.total * 24/(24-gap.hours_missing))
      .sort_values("hours_missing", ascending=False).head().round(1))
```

The scaled value is an illustrative estimate under the stated assumption, not a corrected measurement. It is especially inappropriate for a day with a nonexistent local hour. Preserve the original data and record any imputation in a derived table, with an indicator for imputed observations.

:::widget w3-missing Compare a mean under different missing-value assumptions
Switch from leaving the simulated missing hour unmeasured to filling zero. Compare the unchanged sum and the changed denominator and mean.
:::

### Zero runs

A zero can be valid in an hour with little traffic. Long consecutive runs of zero counts warrant investigation. Sort by timestamp, form a Boolean indicator, and start a new group whenever the indicator becomes false. To interpret a run as consecutive hours, ensure that the time grid is complete and unique.

```python run
s = h.sort_values("timestamp")
zero = s.total.eq(0)
runs = s[zero].groupby((~zero).cumsum()[zero]).timestamp.agg(["min", "max", "size"])
print(runs.nlargest(5, "size").to_string(index=False))
print("whole days of zero:", day[day.total.eq(0)].to_string(index=False))
```

The longest run is 133 consecutive labelled hours, from 13 November 2026 at midnight through 18 November at noon. It includes 120 hours in the five whole dates from 13 to 17 November. It is almost certainly not a record of zero crossings over that entire interval, but the cause is unknown. The count columns agree with each other even during this run. A check of their arithmetic relation alone cannot catch it.

:::quiz
Which condition can identify an absent row?
- [x] Compare observed keys with an expected grid. :: A row that is absent cannot be found among the rows that exist. Build the list of hours that should be there and take the difference, as the first code block of this section does.
- [ ] Search total IS NULL. :: IS NULL finds rows that exist and have no count. An absent row has no place in which a NULL could stand.
- [ ] Search total = 0. :: This finds rows with a recorded zero. Those rows exist, so they say nothing about hours that are not in the file.
- [ ] Check the maximum count. :: The maximum is computed from the rows that exist. It does not change when a quiet hour is removed from the file.
:::

:::quiz
A sensor fails only above an unobserved traffic threshold, conditional on all known variables. Which mechanism is this?
- [ ] MCAR :: MCAR needs the chance of failure to be unrelated to everything, including the traffic. Here the failure depends on the traffic itself.
- [ ] MAR :: MAR would allow the failure to depend on known variables such as rain. Here it still depends on the unrecorded traffic after all known variables are taken into account.
- [x] MNAR :: The value that is missing decides whether it is missing: the busiest hours are lost. A mean of the observed hours is then too low, and no observed variable can correct it.
- [ ] A timezone conversion :: A timezone conversion changes the labels of hours. It does not make a sensor fail at high traffic.
:::

## Shape, values and contracts {#contracts wed}

Yesterday your analysis worked. Today's file has the same column names, but one timestamp occurs twice and a few counts are negative. Your script still runs and prints a number that looks reasonable. A contract is a check that stops the script before that number is produced.

Before you calculate anything from a table, decide what invalid data looks like. A duplicate key, a negative count and a fractional count violate the intended representation. An unusually high count is a different matter. It may be correct. An outlier is a value unusual relative to a chosen reference distribution. To treat it as an error requires evidence about the process that produced it. A unit change can also create outliers, but values can fall in plausible ranges even after a unit change.

A wide table puts related measures in columns. A long table represents the measure name as a variable. For example, convert the two component columns to a long table so that one group operation can calculate a mean for each component.

```python run
long = h.melt(id_vars="timestamp", value_vars=["nb", "sb"],
              var_name="component", value_name="count")
print(long.head())
print(long.groupby("component")["count"].mean().round(2))
print("duplicate composite keys:", long.duplicated(["timestamp", "component"]).sum())
```

The timestamp alone is no longer a key. The pair of timestamp and component identifies a row. When you pivot back to wide form, the combination must be unique or you must choose an aggregation. A pivot table with a default aggregation may hide duplicates by averaging their values. Check uniqueness before reshaping. Never sum total together with its components to measure overall bridge traffic, because the total already includes those components.

A **data contract** is an explicit agreement about permitted values and structure that can be validated automatically. Pandera lets you express a contract as a schema with column types and checks. Define one that requires nonnegative integral counts, allows missing counts, and requires unique timestamps. The columns should be missing together or observed together, and observed totals should equal the sum of their components.

```python run
import pandera.pandas as pa
def coherent(d):
    counts = d[["total", "nb", "sb"]]
    return counts.isna().all(axis=1) | (
        counts.notna().all(axis=1) & d.total.eq(d.nb + d.sb)
    )
schema = pa.DataFrameSchema({
    "timestamp": pa.Column("datetime64[ns]", unique=True),
    **{c: pa.Column(float, nullable=True,
                    checks=[pa.Check.ge(0), pa.Check(lambda x: x % 1 == 0)])
       for c in ["total", "nb", "sb"]}
}, checks=pa.Check(coherent, ignore_na=False, name="components_agree"), strict=True)
print("validated rows:", len(schema.validate(h.astype({"timestamp":"datetime64[ns]"}), lazy=True)))
```

The explicit timestamp cast gives the schema a consistent resolution. The count representation is floating point here because it supports missing values; the integral check constrains the observed values. The cross-column check uses the entire table to compare columns. It allows rows with all counts missing and rejects partially missing components. Setting ignore_na=False is important for this whole-table check, because missing values are part of what you need to inspect.

Lazy validation collects multiple violations before reporting them. This helps when inspecting an unfamiliar file with several kinds of corruption. The failure report includes information about which checks failed. A program that continues after silently discarding invalid rows conceals how much data it has changed.

```python run
bad = h.head().copy().astype({"timestamp":"datetime64[ns]"})
bad.loc[0, "nb"] = -1
bad.loc[1, "total"] = 0.5
try:
    schema.validate(bad, lazy=True)
except pa.errors.SchemaErrors as e:
    print(e.failure_cases.to_string(index=False))
```

You should read the error as a list of failed constraints. The same row can fail several constraints. Therefore the number of failure cases is not necessarily the number of corrupt rows. A column name and index can help you locate the source, but a cross-column or whole-table check may report a table-level failure.

### Contracts for observations and for analysis

The original snapshot itself has suspicious zero runs. A contract that declares all data scientifically trustworthy would fail on the original. Distinguish a representation contract from a quality gate used for a particular analysis. A snapshot regression check might permit the known historical interval while rejecting unexpected additional long runs. An analysis quality gate might reject even that interval until the analyst has a defensible handling strategy.

```python run
def max_zero_run(d):
    z = d.sort_values("timestamp").total.eq(0)
    return int(z.groupby((~z).cumsum()).sum().max())
gate = pa.DataFrameSchema(checks=pa.Check(
    lambda d: max_zero_run(d) < 24, name="no_day_long_zero_run"))
try:
    gate.validate(h, lazy=True)
except pa.errors.SchemaErrors as e:
    print(e.failure_cases.to_string(index=False))
```

This is a deliberate failure. The gate assumes the expected complete hourly grid. If that assumption fails, adjacent rows need not represent adjacent hours. Check continuity first or reset runs at time gaps. The threshold is an investigation policy, not an established physical limit. For an unchanged snapshot, an allowlist of known intervals can distinguish expected findings from new anomalies, provided it is tied to a documented snapshot and used with care. Do not silently extend that list whenever a check fails.

:::quiz
What does a range check on total detect?
- [ ] All sensor failures. :: A sensor that is stuck can write values inside the range. The 133 hours of zero in November 2026 pass the check `total >= 0`.
- [x] Values outside the specified range. :: A check finds exactly what its condition says: values below or above the limits. Every other fault needs its own check.
- [ ] Every unit error. :: A value in the wrong unit may still lie inside the range. A daily maximum of 20 degrees Celsius is 68 in Fahrenheit, and both pass a range from -50 to 100.
- [ ] Missing timestamps. :: A range check reads the values of rows that exist. An absent hour has no value to test. Compare the timestamps with the expected grid.
:::

:::quiz
Why use lazy validation?
- [ ] It promises correct data. :: Validation tests only the rules that you wrote. Data can pass every rule and be wrong in a way that no rule mentions.
- [ ] It repairs failed values. :: Validation only reports. It returns the table unchanged or raises an error. What to do with a bad row is your decision.
- [ ] It skips expensive checks. :: "Lazy" means here that the error is raised late, after all checks have run. No check is skipped.
- [x] It can report multiple failures together. :: Without `lazy=True` Pandera stops at the first failed check. With it, the report above lists the failures of several checks in one table, so one run shows you every kind of damage.
:::

:::exercise Test a cross-column violation
Change the total of a small copy while keeping every individual count nonnegative and integral. Show that the contract catches the change.
---solution---
```python run
bad = h.head().copy().astype({"timestamp":"datetime64[ns]"})
bad.loc[0, "total"] += 1
try:
    schema.validate(bad, lazy=True)
except pa.errors.SchemaErrors as e:
    print(e.failure_cases[["check", "index", "failure_case"]].to_string(index=False))
```
The range and integrality checks survive. The component equality supplies independent information.
:::

## From a contract to a repeatable pipeline {#pipeline opt}

Today you checked the join by hand and it was right. In three weeks you change one line of the loading code. The check is not run again, because nobody remembers it, and the fan-out comes back. A check protects you only if it runs every time.

A single successful exploratory notebook is weak protection against future mistakes. Turn your assumptions into tests that run whenever the analysis changes. Continuous integration (CI) means automatically checking changes as they are integrated. You can practise the same idea locally: run the snapshot tests and the checks on the input to each analysis step. Tests should fail if the code silently changes grain or loses keys.

For a function that joins weather to hourly counts, a minimal test can use the real snapshot and check key uniqueness, row count, coverage and missing keys. A second test deliberately duplicates a daily key and expects an error. Testing a failing input is important because a test that can never fail provides no protection. A successful positive case establishes compatibility with the intended data; a negative case demonstrates sensitivity to a specific fault.

```python run
def enrich(hourly, weather):
    left = hourly.assign(date=hourly.timestamp.dt.normalize())
    assert left.timestamp.notna().all()
    assert left.timestamp.is_unique
    assert weather.date.notna().all()
    result = left.merge(weather, on="date", how="left",
                        validate="many_to_one", indicator=True)
    assert len(result) == len(left)
    assert result["_merge"].eq("both").all()
    return result
print(len(enrich(h, w)))
try:
    enrich(h, bad_weather)
except pd.errors.MergeError:
    print("duplicate weather rejected")
try:
    enrich(pd.concat([h, h.iloc[:1]]), w)
except AssertionError:
    print("duplicate hourly timestamp rejected")
else:
    raise RuntimeError("duplicate escaped validation")
```

Many-to-one validation permits repeated left join dates and therefore cannot enforce unique hourly timestamps. The separate timestamp assertion checks the hourly grain. These assertions are suitable for a classroom test. In an application where Python might be run with assertions disabled, use explicit exceptions for input validation. In either case the response to a failed check should include enough information to investigate it. A message saying only that the program failed is less helpful than a message specifying the key or column and the expected relationship.

### CSV and Parquet

CSV is convenient for exchanging text data. It does not store a rich schema alongside each column; the reader must infer or specify types. Date parsing, missing-value conventions and identifiers with leading zeros need particular attention. Parquet stores column-oriented binary data with type information. It supports reading selected columns without parsing a text field for every value. Compression can reduce storage use, but the actual size depends on the values and encoding.

```python run
from pathlib import Path
Path("data/clean").mkdir(exist_ok=True)
p = Path("data/clean/week3_hourly.parquet")
h.to_parquet(p, index=False)
back = pd.read_parquet(p)
pd.testing.assert_frame_equal(h, back)
print("CSV bytes:", Path("data/raw/fremont_hourly.csv").stat().st_size)
print("Parquet bytes:", p.stat().st_size)
print(q("SELECT count(*) AS n FROM read_parquet('data/clean/week3_hourly.parquet')"))
```

This is a size comparison for these particular encodings, not a benchmark of execution speeds. Both formats can contain invalid measurements. Parquet makes a type part of the file representation, but a wrong unit or a duplicated observation can still satisfy that type. Keep the raw CSV unchanged and make the derived Parquet reproducible from code.

:::quiz
Why keep the raw file when you save a typed derived file?
- [x] It lets you audit what parsing and transformation changed. :: If a step of your code changed a value, only a comparison with the raw file can show it. Without the raw file the derived file is the only witness.
- [ ] Parquet cannot store missing data. :: Parquet stores missing values. The table read back above was equal to the original, including its missing counts.
- [ ] CSV is always smaller. :: In the output above the CSV file is the larger one, and for another table the result may differ. Size is not the reason to keep the source.
- [ ] Typed files prove sensor accuracy. :: A type says that a value is a number or a date. A wrong count is still a number.
:::

:::predict A daily weather key appears twice with identical measurements. Does that make the join safe?
No. The join emits two matching pairs for every corresponding hourly row. Equality of the measures does not establish uniqueness of the key.
:::

:::quiz
What does a successful schema validation establish?
- [ ] The measurements are physically accurate. :: The schema has access only to stored data and predicates, so a broken sensor can pass.
- [ ] The research conclusion is causal. :: A table contract cannot establish the assumptions needed to identify a causal effect.
- [x] The specified constraints held for this input. :: This is evidence about the explicit predicates applied to the table.
- [ ] Future data will satisfy the schema. :: A successful execution concerns the current input and future files still require validation.
:::

:::exercise Check an all-missing group
Construct a group with no available measurements and compare the default pandas sum with the SQL sum.
---solution---
```python run
empty_measurements = pd.DataFrame({"count": [np.nan, np.nan]})
print(empty_measurements["count"].sum())
print(empty_measurements["count"].sum(min_count=1))
print(q('SELECT sum("count") AS s FROM empty_measurements'))
```
The default pandas result describes an empty sum, while the minimum count requirement preserves the unavailable measurement. Use the latter when zero would be misleading.
:::

## Common mistakes {#mistakes}

Most mistakes of this week raise no error. They show up as a number that is too large, too small or too smooth. Use the table to go from what you see to the first thing to check.

| Symptom | Possible cause | First check |
|---|---|---|
| Precipitation is too large | Daily values repeated | Sum at daily grain |
| Empty anti-selection | NULL inside NOT IN | Inspect excluded identifiers |
| Lost observations | Inner join with unmatched keys | Anti join |
| Smooth but misleading curve | Rolling mean includes suspected outage | Inspect raw time series |
| Zero daily sum | Missing values treated as zero | Count observed values |
| Repeated key after reshaping | Grain changed | Test composite key |
| Correct schema, suspicious series | Failure outside representation constraints | Inspect runs and context |

When results disagree across tools, make the smallest possible comparison. Use the same date range, filter, keys, treatment of missing values and ordering. Compare a simple group by date before comparing a complex rolling statistic. If both tools reproduce an incorrect interpretation, consistency will not save the conclusion. The purpose of documenting the grain and unit is to find errors that syntax checks cannot see.

## Reference {#reference ref}

You know what you want to ask about a table and have forgotten how to write it. Find the question on the left and the pattern on the right.

| Question | Pattern |
|---|---|
| How many observations? | COUNT(*) |
| How many measured counts? | COUNT(total) |
| Are stored keys NULL? | WHERE key IS NULL |
| Are expected rows absent? | Expected-grid anti join |
| Are keys repeated? | GROUP BY key HAVING COUNT(*) > 1 |
| Which keys lack a match? | ANTI JOIN |
| Can right keys repeat? | pandas merge with validate="many_to_one" |
| Previous observation? | LAG over explicit order |
| Is the file internally coherent? | Pandera schema and table check |

For this week's practical work, go to [Sabotage and contracts](lab3.html). Your goal is to show that a rule rejects a purposeful corruption and accepts the original snapshot under its documented assumptions.

## Key terms {#terms ref}

When a join goes wrong, you will have to explain it to someone with these words. Try to say each meaning in your own sentence before you turn the card.

:::cards
- Grain :: What one row stands for, such as one hour or one student.
- Key :: A column whose value is different in every row, like a student number.
- Composite key :: A key consisting of several columns.
- Unit :: Physical meaning of a measured quantity.
- SQL :: Structured Query Language.
- WHERE :: Filter input rows by a predicate.
- GROUP BY :: Partition rows into groups.
- HAVING :: Filter groups.
- ORDER BY :: Specify result order.
- Aggregate :: Reduce a collection to a summary.
- NULL :: A value that is not there: an unanswered question, not a zero.
- Three-valued logic :: True, false and unknown.
- Inner join :: Return one row for each matching pair.
- Left join :: Preserve left rows and attach matches.
- Anti join :: Return left rows without a match.
- Fan-out :: One row copied because its key matches several rows of the other table.
- Cardinality :: Allowed multiplicity of matches.
- Window function :: Calculate across related rows while retaining rows.
- CTE :: Named intermediate query result.
- MCAR :: Missing completely at random.
- MAR :: Missing at random conditional on observed information.
- MNAR :: Missingness depending on unavailable values after conditioning.
- Schema :: Rules for table structure and values.
- Lazy validation :: Collect multiple validation failures.
- Parquet :: Typed column-oriented file format.
:::
