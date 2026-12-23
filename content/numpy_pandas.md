# NumPy and pandas

You will learn to turn the bridge records into arrays of numbers and into tables with named columns. You will select rows, calculate summaries, and keep the meaning of missing counts. If you have never used NumPy or pandas, start with [Tables from zero](#tables-zero). It takes 25 to 30 minutes and uses a class list of four students, so you can check every result by eye. The later sections apply the same operations to the real hourly file, and you can read them one at a time when a chapter links to them. Work from the project root and run the examples in order. Before you trust a result, ask what each direction of the table, each row label and each missing value means. Nothing on this page is handed in.

## Tables from zero {#tables-zero}

A lecturer gives you a class list and asks three things: who passed the exam, what the average of each group is, and which phone number belongs to each student. With four students you answer by looking. The bridge file has 124,128 rows, so there you must tell the computer what to do, and you cannot look at the result to see whether it is right. This section does every step first by hand on four rows, then in code, so that you know what the code should return before you run it on a table that is too big to read.

Two libraries do the work. **NumPy** stores numbers in rectangular blocks and does arithmetic on a whole block at once. **pandas** puts names on the columns, so that a block of numbers becomes a table you can read. A library is code that other people wrote and that you load with `import`. The short names `np` and `pd` are a habit that almost every text follows.

### An array is a vector or a matrix

An **array** is the NumPy name for a rectangular block of values of one kind. With one direction it is a vector. With two directions it is a matrix. Here are the marks of four students: one row for each student, the first column for the quiz, the second for the exam.

```python run
import numpy as np
import pandas as pd
scores = np.array([[62, 70],
                   [88, 54],
                   [45, 91],
                   [77, 83]])
print(scores)
print(scores.shape)
```

The **shape** `(4, 2)` is what you would write as $4 \times 2$ in linear algebra: four rows, two columns. You read one entry with two positions in square brackets. Counting starts at 0, so `scores[2, 1]` is row 2, column 1: the exam mark 91 of the third student. A colon means "all of them": `scores[:, 0]` is the whole first column, the vector of the four quiz marks.

### Adding along a direction

"Add up the marks" has two meanings. You can add down each column and get one total for the quiz and one for the exam. Or you can add across each row and get one total for each student. NumPy calls a direction an **axis**. Axis 0 runs down the rows and axis 1 runs across the columns. The argument `axis` names the direction that is added away and disappears.

Do it by hand first. Down the columns: $62 + 88 + 45 + 77 = 272$ and $70 + 54 + 91 + 83 = 298$. Across the rows: $62 + 70 = 132$, then 142, 136 and 160.

You know both operations from linear algebra. Write $A$ for the $4 \times 2$ matrix and $\mathbf{1}$ for a vector of ones. With four ones, $\mathbf{1}^\top A$ is a row of two column sums. With two ones, $A\mathbf{1}$ is a column of four row sums. The two vectors of ones have different lengths, and that is the whole difference between the two sums.

```python run
print(scores.sum(axis=0), np.ones(4, dtype=int) @ scores)
print(scores.sum(axis=1), scores @ np.ones(2, dtype=int))
```

The sign `@` is matrix multiplication. Each line prints the same vector twice, once from `sum` and once from the product with ones. A sum over axis 0 has length 2 and a sum over axis 1 has length 4. If the length of a result surprises you, you added along the other direction.

:::predict What does `scores.mean(axis=0)` return: two numbers or four?
Two. Axis 0, the direction of the students, is averaged away, and one mean is left for each column. They are the column sums 272 and 298 divided by 4.

```python run
print(scores.mean(axis=0))
```
:::

### A comparison gives a vector of True and False

Who has more than 60 in the quiz? By hand you go down the first column: 62 yes, 88 yes, 45 no, 77 yes. A comparison on an array does the same. It asks the question once for each entry and answers with a vector of `True` and `False`. Such a vector is called a **mask**, because it covers the rows you do not want.

```python run
keep = scores[:, 0] > 60
print(keep)
print(scores[keep])
print(keep.sum())
```

Putting the mask inside the square brackets keeps the rows where it says `True` and drops the others. The third student is gone and three rows are left. The last line is a useful habit: in arithmetic `True` counts as 1 and `False` as 0, so the sum of a mask is the number of rows it keeps. Print it before you use a mask on a large table. A mask that keeps 0 rows or all rows is usually a mistake in the condition.

### A data frame is a table with named columns

The array has a weakness. Nothing in it says that column 0 is the quiz, and it cannot hold a student's group, because a letter is not a number. A **data frame** is the pandas name for a table in which every column has a name and its own type. One column can hold whole numbers, another text, another dates.

```python run
students = pd.DataFrame({
    "id":    [101, 102, 103, 104],
    "group": ["A", "B", "A", "B"],
    "quiz":  [62, 88, 45, 77],
    "exam":  [70, 54, 91, 83],
})
print(students)
print(students.dtypes)
```

The numbers 0 to 3 on the left are row labels that pandas adds. They are not data. The second print shows the type of each column, which pandas calls its **dtype**: whole numbers for three columns and text for `group`.

Before going on, say what one row stands for: one student. This is the **grain** of the table. The column `id` is the student number. No two rows share it, so it tells you exactly which row you mean. Such a column is a **key**. A name looks like a key and is not one, because two students can have the same name.

### Reading `d["x"]` and `d[d["x"] > 0]`

Almost every pandas text contains these two patterns. Read them from the inside out.

- `students["exam"]` takes one column by its name. The result is a single labelled column, which pandas calls a **Series**.
- `students["exam"] > 60` compares every entry of that column with 60. The result is a mask, as before.
- `students[students["exam"] > 60]` puts the mask in the brackets and keeps the rows where it is `True`.

So square brackets with a name choose a column, and square brackets with a mask choose rows.

```python run
print(students["exam"])
print(students["exam"] > 60)
print(students[students["exam"] > 60])
```

Check it by eye: 70 yes, 54 no, 91 yes, 83 yes. The row of student 102 is dropped. The row labels 0, 2 and 3 stay with their rows, so you can still see which rows of the first table these are.

:::quiz
`students[students["quiz"] > students["exam"]]` is run on the table above. How many rows does it return?
- [ ] 4 :: This is the number of rows before the filter. A mask keeps a row only where the comparison is `True`, so count the `True` values first.
- [ ] 2 :: Two is the number of columns compared. The comparison is made once for each row: 62 > 70, 88 > 54, 45 > 91, 77 > 83.
- [x] 1 :: Only 88 > 54 is true, so the mask is False, True, False, False and the row of student 102 is kept.
- [ ] 0 :: You would get no rows if no student had a higher quiz mark than exam mark. Student 102 has 88 and 54.
:::

### Filter, group and match

Three operations cover most of what you will do with a table. You have just seen the first.

**Filter**: keep the rows that satisfy a condition. The grain stays the same and the number of rows goes down.

**Group**: put the rows that share a value together, then write one summary for each set. By hand, for the mean exam mark of each group: group A has students 101 and 103, with $(70 + 91)/2 = 80.5$. Group B has students 102 and 104, with $(54 + 83)/2 = 68.5$.

```python run
print(students.groupby("group")["exam"].mean())
```

Read the line from left to right: split the rows by `group`, take the column `exam` in each part, and compute its mean. Notice what happened to the grain. One row of the result stands for a group, not for a student, and the single students cannot be recovered from it.

**Match**: put two tables side by side with the help of a key. The office keeps a second list with phone numbers.

```python run
phones = pd.DataFrame({
    "id":    [101, 103, 103, 105],
    "phone": ["0911", "0922", "0933", "0955"],
})
print(phones)
```

Match the two lists by hand, one student at a time, as you would match two class lists by student number. Student 101 has one phone number: one pair. Student 102 is not in the phone list: no pair. Student 103 has two phone numbers: two pairs. Student 104: no pair. The number 105 in the phone list belongs to nobody in the class: no pair. That makes three pairs. In pandas this operation is called `merge`, and in the language SQL it is called a **join**.

```python run
matched = students.merge(phones, on="id")
print(matched)
print(len(students), "students,", len(matched), "rows after the match")
print("exam total, class list:", students["exam"].sum())
print("exam total, matched list:", matched["exam"].sum())
```

The result has one row for each matching pair, not one row for each student. Two things went wrong without any error message. Students 102 and 104 have disappeared, because they found no partner. Student 103 appears twice, so the exam mark 91 is added twice: the matched total is $70 + 91 + 91 = 252$, and the true total of the class is 298. A row that is copied because its key matches several rows on the other side is called **fan-out**. [Week 3](week3.html#fanout) shows the same mistake on the bridge data, where it makes a rain total about 24 times too large.

Two habits protect you. Before a match, write down what one row of the result should stand for. After it, compare the number of rows with what you expected.

```python run
with_phone = students.merge(phones, on="id", how="left")
print(with_phone)
print(np.nan == np.nan)
print(with_phone["phone"].isna().sum(), "rows without a phone number")
```

With `how="left"` every student is kept. Where no phone number exists, pandas writes `NaN`, which stands for "not a number" and marks a missing value. A missing value is an unanswered question. It is not the number 0 and it is not an empty text. The comparison breaks in one place: two blank answers look the same, but the second line of the output shows that a missing value is not even equal to itself. So never look for missing values with `==`. Ask with `isna()`, as the last line does. Student 103 still appears twice, because `how="left"` saves rows without a partner and does nothing about rows with two partners.

:::quiz
A list of 4 students is matched by student number with a list of library loans. Students 101 and 102 have no loan, student 103 has three loans and student 104 has one. How many rows does `students.merge(loans, on="id")` return?
- [ ] 1 :: This counts student 104 only. Every matching pair gives a row, so the three loans of student 103 give three more rows.
- [x] 4 :: Three pairs for student 103 and one for student 104. The result has four rows, as many as the class list, and still two students are absent and one is there three times. An equal row count does not show that the match was one to one.
- [ ] 6 :: This adds the two students without a loan. They have no matching row, so this kind of match drops them. `how="left"` would keep them and give six rows.
- [ ] 12 :: Four times three would pair every student with every loan. A match pairs only rows whose student numbers are equal.
:::

The rest of this page uses the real bridge file. Its rows are hours, not students, and its key is the time of the hour, but the operations are the ones above.

## Arrays and axes {#arrays}

The bridge file has one row for each hour and two count columns, `nb` and `sb`. "Add them up" can mean a total for each hour or a total for each column. Both give numbers that look reasonable, and the only difference in the code is one small argument.

An array stores values of a common data type, called its dtype, in a rectangular arrangement. The shape records the length along each axis. An axis is a direction in that arrangement. A reduction such as sum removes an axis unless you explicitly keep it.

```python run
import numpy as np
import pandas as pd
from src.bridge import load_hourly, load_weather, daily_totals
d = load_hourly()
a = d[["nb", "sb"]].head(4).to_numpy()
print(a, a.shape, a.dtype)
print(a.sum(axis=0), a.sum(axis=1))
```

The row direction represents successive hours. The column direction represents the two recorded channels. Summing down the rows gives a subtotal for each channel. Summing across the columns gives a count for each hour. Both answers contain believable numbers, but they answer different questions. Compare the second answer to the corresponding total column before proceeding.

:::widget np-axis Which direction disappears?
Switch the axis and change the first count to watch which subtotals change. This small simulated table represents hourly channel counts.
:::

:::predict What shape will a sum across the channel axis have?
It will have one value per row. The channel axis is removed. Use `keepdims=True` if a later operation needs the length-one channel axis.
:::

```python run
print(a.sum(axis=1).shape, a.sum(axis=1, keepdims=True).shape)
print(np.array_equal(a.sum(axis=1), d.total.head(len(a))))
```

The floating point dtype can represent missing values as NaN (not a number). A count is conceptually an integer, but its storage may need to represent absence. Changing dtype can also change arithmetic. A narrow integer type has a limited range. Before casting a whole array, examine the expected range and missingness. In particular, converting a floating array containing NaN to an ordinary integer array is not a method of recovering missing counts. Recovering a count would require evidence about the sensor. Changing a representation cannot create that evidence.

:::quiz
Which operation produces a subtotal for each channel?
- [x] Sum over axis zero. :: It removes the row direction, leaving a separate subtotal for each of the original channel columns.
- [ ] Sum over axis one. :: It removes channels, leaving one combined hourly measurement rather than separate channel subtotals.
- [ ] Sum without an axis. :: It removes every direction, producing a scalar that combines all hours and all channels.
- [ ] Transpose. :: It exchanges directions without adding, so the result still contains every original measurement.
:::

## Selection and broadcasting {#broadcast}

You want only the hours in which the `nb` count is higher than the `sb` count. Then you want to subtract the mean of each column from that column. Writing a loop for every request of this kind is slow, and it is easy to be wrong by one position without noticing.

An array index is a position. A slice selects a range with the stop position excluded. A Boolean mask is an array of truth values that selects the corresponding entries. In a table of hourly counts, a mask of rows should have the same length as the row axis. A mask on all cells produces a different result because it selects individual cells, losing the original rectangular structure.

```python run
print(a[:, 0])
mask = a[:, 0] > a[:, 1]
print(mask, a[mask])
```

Broadcasting allows arithmetic between compatible shapes. NumPy compares dimensions from the right. Equal lengths fit, and a length of one can expand to match the other operand. Missing leading dimensions behave like dimensions of length one. If neither length is one and the lengths differ, the operation fails. This rule matters because your intention is invisible to the computer. An operation can succeed while pairing the wrong quantities.

Suppose you want to subtract each channel's mean from that channel. Compute the means by reducing the row axis. The resulting vector fits the last axis, so it is subtracted from each row. This is called centring. Its check is that each centred channel has mean approximately zero. The residual has the same unit as the original measurement.

```python run
centred = a - a.mean(axis=0)
print(centred)
print(centred.mean(axis=0))
```

:::widget np-broadcast Subtract channel means
Step through the matching of dimensions and the subtraction, then change the first count. The values are simulated.
:::

```python run fail
a - a.mean(axis=1)
```

The failed operation tried to match a vector of row means to the channel direction. Add a length-one axis on the right to align each row mean with the corresponding row. This computes a different residual: each channel relative to its hourly average. That is a useful quantity for comparing the channels, but it removes information about the overall level of traffic.

```python run
print(a - a.mean(axis=1, keepdims=True))
```

:::quiz
What makes broadcasting valid?
- [ ] Both arrays have the same number of elements. :: Total size does not determine alignment, since arrays with equal sizes can have incompatible trailing dimensions.
- [x] Trailing dimensions match or have length one. :: This is the shape rule, which allows a channel vector to be applied across every row.
- [ ] Both arrays contain integers. :: Dtype determines representation and arithmetic, while shape determines whether the arrays can align.
- [ ] Every array is square. :: Rectangular arrays work as well, provided corresponding lengths match or one of them is one.
:::

:::exercise Check centring
Compute row-centred values and test their row means.
---solution---
```python run
r = a - a.mean(axis=1, keepdims=True)
assert np.allclose(r.mean(axis=1), 0)
print(r)
```
A test with a tolerance accounts for floating point arithmetic. The displayed rows have opposite channel deviations because the two deviations from their shared mean must add to zero. This check can detect some axis errors. It is insufficient on its own, as the following square-array example shows. It does not check that the original channel counts were correctly recorded.
:::

### A square array can hide a broadcasting mistake

Suppose the simulated hourly counts are `[[1, 3], [2, 2]]`. You want to subtract each row's mean. The wrong expression below subtracts the column means. Both arrays have the same shape and both have zero row means.

```python run
square = np.array([[1, 3], [2, 2]])
wrong = square - square.mean(axis=0)
right = square - square.mean(axis=1, keepdims=True)
explicit = np.array([row - row.mean() for row in square])
print("Wrong:", wrong)
print("Right:", right)
print("Both row means zero:", np.allclose(wrong.mean(axis=1), 0),
      np.allclose(right.mean(axis=1), 0))
assert np.allclose(right, explicit)
assert not np.allclose(wrong, explicit)
```

The correct first residual row is obtained by subtracting its own mean from each entry. Explicit row-by-row subtraction is an independent calculation that detects the wrong pairing even when the shape and zero-mean checks pass.

## Vector operations and ownership {#vector}

A loop over 124,128 hourly rows is slow in Python, and a formula hidden inside a loop is hard to compare with the formula on paper. There is a second problem in this section: a selection can share its memory with the raw counts, so a change to the selection changes the data you loaded.

A loop over individual Python numbers can be replaced by arithmetic on whole arrays. This is vectorisation. Operations such as addition, comparison and multiplication express the mathematical operation directly. It also reduces the overhead of repeatedly executing Python code. The benefit depends on the operation and the amount of data. A large intermediate array can consume much more memory than a loop that handles one record at a time.

```python run
x = d[["nb", "sb"]].to_numpy()
known = np.isfinite(x).all(axis=1)
print(known.sum())
print(np.allclose(x[known].sum(axis=1), d.total.to_numpy()[known]))
```

A slice can refer to the same memory as the original array. Such an array is called a view. Changing a view can change the original values. Advanced indexing, including selection using a Boolean array, creates a copy when used to read values. You can check sharing with `np.shares_memory`. This is important when an analysis modifies a temporary selection. A later calculation could otherwise use altered raw counts.

```python run
b = a.copy()
v = b[:, 0]
c = b[b[:, 0] >= 0]
print(np.shares_memory(b, v), np.shares_memory(b, c))
v[:] = -1
print(b)
```

For an independent experiment, call `copy()` explicitly before changing values. Keep the original array available for comparison. Assigning a variable name to another variable does not make a copy. Assignment using an index is also different from reading through an index: `b[mask] = value` writes into the original array.

A random generator gives you a controlled way to choose observations for a manual check. Its seed fixes the initial state of the generator. Each draw advances the state. A repeated seed can recreate the sequence in the same environment. It cannot guarantee that the selected hours represent all hours. For example, sampling rows uniformly gives more weight to years with more recorded hours, and a random subset may contain no outage at all.

```python run
rng = np.random.default_rng(2027)
idx = rng.choice(len(d), size=5, replace=False)
print(d.iloc[idx].to_string(index=False))
```

:::quiz
What is the effect of assigning to an ordinary NumPy slice?
- [ ] It changes only the variable name. :: `v = b[:, 0]` gives the name `v` to a part of `b`, but `v[:] = -1` writes into the cells themselves. Print `b` afterwards to see the changed column.
- [ ] It always raises an exception. :: An ordinary array is writable, so the assignment succeeds without a message. That silence is the danger: nothing tells you that the raw counts changed.
- [x] It can change the original array. :: A slice is a view, which shares memory with the array it came from. In the example above, `v[:] = -1` replaced the first column of `b`. Call `copy()` first if you want to experiment.
- [ ] It changes the CSV. :: The array is in memory. The file on disk changes only when you write it again, so the damage stays in this session, where every later calculation uses it.
:::

## Labelled tables and safe input {#tables}

An array knows that a value is in row 3, column 1. It does not know which hour that is, or which counter. When you sort or filter, the positions change, and you need the labels to stay with the values.

A DataFrame is a table whose rows and columns have labels. Each column is a Series with its own dtype and row labels. You can use arithmetic on Series, but pandas aligns them by label before arithmetic. For numerical arrays the pairing is positional. These two conventions are useful for different jobs. If you add counts from tables that have been sorted independently, label alignment can preserve correct pairings, provided the labels identify the same records.

```python run
print(d.dtypes)
print(type(d.total).__name__, type(d[["total"]]).__name__)
s = pd.Series([10, 20], index=["morning", "evening"])
t = pd.Series([30, 40], index=["evening", "morning"])
print(s+t)
```

A CSV is text with separators. It has no reliable stored schema, meaning the specification of column names and types. Supply the expected types when reading it. Use nullable integer types for counts so that missing records retain their meaning. Ask pandas to parse dates, then check that parsing worked. A date-looking text value is not sufficient for time arithmetic.

```python run
h = pd.read_csv("data/raw/fremont_hourly.csv",
                dtype={"nb":"Int64","sb":"Int64","total":"Int64"},
                parse_dates=["timestamp"])
assert pd.api.types.is_datetime64_any_dtype(h.timestamp)
assert h.timestamp.notna().all() and h.timestamp.is_unique
print(h.dtypes)
```

The timestamp is a local clock label. The file does not supply an offset for each record. You can group by recorded local hour, but you should not interpret the labels as absolute instants in UTC. Before doing elapsed-time arithmetic across daylight-saving transitions, you need a rule for representing those transitions. The project snapshot retains the source labels.

Use `loc` for label selection and `iloc` for positional selection. Select rows and columns in a single call when you plan to update the original table. A Boolean Series can be aligned to the table by index. This makes it dangerous to reuse a mask after changing labels or constructing a new index. Build the mask from the table on which you intend to use it.

```python run
morning = h.timestamp.dt.hour.eq(8)
print(h.loc[morning, ["timestamp","total"]].head())
h["channel_sum"] = h.nb + h.sb
print(h.channel_sum.equals(h.total))
```

:::quiz
Which selection preserves a DataFrame with a single column?
- [ ] `h.total` :: The dot form returns one column as a Series, as the `type` output above shows. A later step that expects a table with column names, such as a merge, then behaves differently.
- [ ] `h["total"]` :: One name in single brackets returns a Series, the same object as `h.total`. Put the name in a list to keep a table.
- [ ] `h.total.to_numpy()` :: This returns a bare array. The column name and the row labels are lost, so nothing ties a value to its hour any more.
- [x] `h[["total"]]` :: The inner brackets make a list of column names, here a list of one. A list of names always returns a DataFrame, as the `type` output above shows.
:::

## Missing values and ownership {#missing}

In the file 30 rows have no count. If you fill those rows with zero, you report a measurement that was never made and the hourly mean becomes too low. If you drop them without saying so, a daily total is too small and your reader does not know it. Neither mistake raises an error.

A missing count is a statement about observation, while a zero is a recorded value. Neither means that an hour can automatically be removed from an analysis. A daily total from incomplete hourly data is a partial total. It can be reported with its coverage, or excluded under an explicit rule. If all counts within a day are absent, a sum should be absent rather than zero.

```python run
print(h.isna().sum())
empty = pd.Series([pd.NA], dtype="Int64")
print(empty.sum(), empty.sum(min_count=1))
```

Forward filling assumes the previous measurement is a reasonable substitute. Interpolation assumes a pattern between neighbouring observations. Neither assumption follows from a missing value. Hourly traffic changes sharply around commuting times, so even a short gap could remove a substantial part of a daily total. Filling a missing entry with a chosen value is called imputation. Record how many entries it affects.

The [pandas migration guide](https://pandas.pydata.org/docs/user_guide/migration.html#copy-on-write-cow) explains Copy-on-Write in pandas 3. A derived Series or DataFrame behaves independently of its parent. Storage can be shared until a write requires copying. Chained assignment never updates the original table. Use a single `loc` assignment instead.

```python run
print(pd.__version__)
demo = h.head().copy()
before = demo.total.copy()
demo["total"][demo.total > 0] = 0
print(demo.total.equals(before))
demo.loc[demo.total > 0, "total"] = 0
print(demo.total)
```

This experiment is on a small copy of the data. It is deliberately destructive to those temporary counts and should never be applied to the source file. If you want to create a flag for suspicious records, add a new Boolean column instead of overwriting the measurement.

:::quiz
In pandas 3, how do you update the original table for selected rows?
- [x] `h.loc[mask, "total"] = value` :: One call names the rows and the column of `h` itself, so the write goes into the table. This is the form the experiment above used with success.
- [ ] `h["total"][mask] = value` :: The first brackets produce a separate column and the write goes into that. In the experiment above the table was unchanged after this form.
- [ ] `h[mask]["total"] = value` :: `h[mask]` is a new table of the selected rows. The value is written into that temporary table, which is then thrown away, and `h` keeps its old values.
- [ ] `h.total.to_numpy()[mask] = value` :: This can encounter read-only storage and bypasses the table API.
:::

:::exercise Count missing measurements and recorded zeros separately
Find both counts without filling any entries.
---solution---
```python run
print(h.total.isna().sum(), h.total.eq(0).sum())
```
The equality comparison excludes unknown counts from the sum of true values. The first result is a count of absent measurements, whereas the second counts recorded zeros. A zero may be a valid measurement or evidence of a sensor fault. Neither calculation determines which explanation applies. Preserve both categories in your evidence report.
:::

A missing measurement occupies an existing row. A missing timestamp label has no row at all, so `isna()` cannot find it. Construct the expected local-label grid and compare it with the observed labels.

```python run
expected = pd.date_range("2012-10-03", "2026-11-30 23:00", freq="h")
observed = pd.DatetimeIndex(h.timestamp)
print("Missing measurements:", h.total.isna().sum())
print("Recorded zeros:", h.total.eq(0).sum())
print("Absent labels:", len(expected.difference(observed)))
print("Unexpected labels:", len(observed.difference(expected)))
assert observed.is_unique
```

There are 30 missing total measurements, 2,052 recorded zeros and no absent timestamp labels. The expected grid describes recorded local clock labels, including labels for hours skipped by daylight saving. It is a coverage check for this snapshot rather than a guarantee of physically elapsed hours.

## Groups and time {#groups}

You want to compare mornings across weekdays. A single average over the whole file combines commute hours and quiet hours. Grouping lets you define which observations belong together. Split the rows by a key, apply a summary inside each group, and combine the summaries into a table. This is split-apply-combine.

:::widget np-group Follow split, apply and combine
Follow a small simulated set of morning observations through grouping by day type, then move the first record to the other group.
:::

```python run
h["hour"] = h.timestamp.dt.hour
h["weekend"] = h.timestamp.dt.day_of_week >= 5
profile = h.groupby(["weekend","hour"]).total.agg(["mean","count","size"])
print(profile.loc[(slice(None),8),:].round(2))
```

Count counts nonmissing values, while size counts rows. Reporting both tells your reader the denominator of a mean. If you average group means, you give equal weight to groups regardless of their sample sizes. A mean over all observed hours gives equal weight to observations. Both are legitimate estimands, or quantities you intend to estimate, but they generally differ. To reproduce the observation mean from group means, weight each group by its number of valid observations.

```python run
weighted = (profile["mean"] * profile["count"]).sum()/profile["count"].sum()
print(round(weighted,3), round(h.total.mean(),3))
```

The date accessor `dt` exposes calendar properties such as year, month and day of week on a datetime Series. Resampling groups a time index into calendar intervals. Rolling computes a statistic within a moving window. Resampling can produce monthly summaries. Rolling preserves a value for each position and is useful for smoothing short-term variation.

```python run
day = daily_totals(d).set_index("date")
monthly = day.total.resample("MS").mean()
smooth = day.total.rolling(7, min_periods=7).mean()
print(monthly.head().round(1))
print(smooth.head(9).round(1))
```

A monthly mean of daily totals differs from a monthly sum. The former has units of counts per day, while the latter has units of counts per month. The first and last month may contain fewer observed days than a full calendar month. Inspect the number of days before comparing sums. A rolling window of observations also differs from a rolling duration if there are gaps in the index. Sort dates and check coverage before computing either. A centred rolling window uses future observations, so it is unsuitable as a predictor available at the current time.

:::quiz
Which aggregation reports the number of observed, nonmissing counts?
- [ ] `size` :: `size` counts rows, including the rows whose count is missing. Used as the denominator of a mean, it would be too large.
- [x] `count` :: `count` leaves out missing values, so it is the denominator that `mean` uses. In the profile above, compare the columns `count` and `size` to see where they differ.
- [ ] `sum` :: `sum` adds the recorded crossings. It tells you how much traffic was recorded, not in how many hours a count exists.
- [ ] `mean` :: `mean` divides the sum by the number of valid values but does not show that number. Ask for `count` beside it.
:::

:::exercise Compare weekend and weekday profiles
Find the hour of maximum mean traffic for each day type.
---solution---
```python run
print(profile["mean"].groupby(level=0).idxmax())
```
This finds a peak in the average profile, not the hour of the largest individual measurement. The multi-index returned by idxmax contains both the day type and hour. Read the hour from each pair. Compare each peak with its neighbouring hours before claiming a strong peak, since a small difference could reflect sampling variation.
:::

## Joining and checking results {#joins}

To ask whether rain matters, each count needs the weather of its day beside it. The weather is in a second table. If one date occurs twice in that table, every matching row is copied, sums become too large, and no error appears.

Weather is recorded by day, while traffic is recorded by hour. Joining on date attaches a weather record to each relevant traffic record. A join matches keys, and repeated keys on both sides create multiple combinations. Use a declared cardinality, the expected relationship between the number of matching rows on each side. See [joins](week3.html#joins) for the consequences of a many-to-many match.

```python run
weather = load_weather()
joined = day.reset_index().merge(weather,on="date",how="left",
                                validate="one_to_one",indicator=True)
print(joined["_merge"].value_counts())
```

Here daily totals have already been computed, so both tables must have unique dates. If you join the hourly table instead, the correct relationship is many-to-one. A left join retains the observations on the left even when a match is absent. The indicator reports which rows actually matched. A successful merge alone cannot establish that the dates refer to the same local calendar convention.

:::quiz
What does validating a one-to-one merge check?
- [ ] The temperature is correct. :: `validate` looks only at the key column. A wrong temperature on a unique date passes; check measurements against their source.
- [ ] Every date matches. :: A date without a partner does not break uniqueness. Coverage is a separate check: read the `_merge` column that `indicator=True` adds.
- [x] Keys are unique on both sides. :: If a date occurred twice in either table, pandas would stop with an error instead of copying rows. This is the protection against fan-out.
- [ ] The source files have identical schemas. :: The two tables share only the key column `date`. Their other columns differ, and that is the reason for merging them.
:::

A good numerical check uses a calculation whose failure modes differ from your main calculation. For the grouped total, independently filter a single hour and calculate its mean. For a join, examine known key values and compare the output row count to the input. For a missingness policy, show the number of records before and after filtering. Assertions are useful because they stop the analysis when a required property fails. They should correspond to a meaningful property, rather than blindly assert the exact output of the same code twice.

:::quiz
Why compare the group means with a direct filter?
- [ ] It makes the sample random. :: Both calculations use the hours that are in the file. A second calculation cannot change how those hours were collected.
- [ ] It removes missing counts. :: Both calculations skip missing counts in the same way. The comparison says nothing about whether skipping them is right; that needs a stated rule.
- [ ] It proves the sensor works. :: Both calculations read the same recorded values, so a fault in the sensor appears in both and they still agree.
- [x] It can reveal a grouping or selection error. :: A wrong group key or a wrong mask is unlikely to produce the same number by a different route, so a disagreement points to the mistake.
:::

## Common mistakes and reference {#reference ref}

Below are two error messages that you will meet when you work with pandas. Read them here once, so that you recognise them in your own work and know where to look.

An ambiguous truth value occurs when you ask Python to treat a whole Boolean Series as a single truth value. Use elementwise operators with parentheses. A missing column produces a key error. Inspect the column names rather than guessing a replacement. A shape error calls for inspecting both shapes, especially their trailing dimensions.

```python run fail
h[(h.hour == 8) and (h.weekend)]
```

```python run fail
h["northbound"]
```

The city's descriptions disagree about the channel directions. Use the actual column names until their physical meaning has been resolved.

| Question | Operation |
|---|---|
| What is stored? | `dtype`, `shape`, `dtypes` |
| Which rows? | `loc`, `iloc`, Boolean masks |
| Which calendar group? | `dt`, `groupby`, `resample` |
| Which existing measurements are missing? | `isna`, `count`, `size` |
| Which timestamp labels are absent? | Expected grid and `difference` |
| Which keys matched? | `merge(..., indicator=True)` |

:::cards
- Array :: Rectangular collection of values with a common dtype.
- Shape :: Length of each dimension.
- Axis :: Dimension along which an operation acts.
- Broadcasting :: Matching dimensions for elementwise operations.
- Mask :: Boolean selection.
- View :: Array sharing underlying memory.
- Copy :: Independent data storage.
- Seed :: Initial state specification for a random generator.
- Series :: Labelled column.
- DataFrame :: Labelled table.
- Groupby :: Split, summarise and recombine records.
- Resample :: Group observations into time intervals.
- Rolling :: Moving window calculation.
- Cardinality :: Match multiplicity in a join.
:::
