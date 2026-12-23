# Python refresher

You may have written Python in another course and forgotten some of the details. This page brings you back to the point where you can read the course scripts, change them with confidence and diagnose an error. You will use ordinary Python and its standard library before turning to pandas and NumPy. Most examples use the bridge snapshot in your project. Run them from bridge-lab with the Python provided by uv. Read the sections that feel unfamiliar, predict what the short programs will print, and compare your predictions with the actual output. Keep a terminal and an editor open so you can try your own variations.

## If you learned another language {#bridge}

You know variables, loops, conditions and functions from a course in C, C++, Java, MATLAB or another language. You do not need to learn them again. You need to know what looks different in Python, and which differences cause mistakes that give no error message.

The same small program, once in C and once in Python: add the counts that are larger than 10.

::::tabs
== Python
```python run session=bridge
def big_sum(counts):
    total = 0
    for c in counts:
        if c > 10:
            total += c
    return total

print(big_sum([4, 13, 9, 20]))
```
== C
```text
int big_sum(int counts[], int n) {
    int total = 0;
    for (int i = 0; i < n; i++) {
        if (counts[i] > 10) {
            total += counts[i];
        }
    }
    return total;
}
```
::::

| In Python | What to know |
|---|---|
| **Indentation is the structure.** | There are no braces. The lines that belong to a loop or a function are moved to the right, by four spaces. One wrong space changes the meaning. |
| **No declarations.** | You write `total = 0`, without a type. The value has a type, the name does not. |
| **`for c in counts`** | The loop runs over the *values*. If you need positions, write `for i in range(n)`, which gives $0,1,\dots,n-1$. |
| **Counting starts at 0**, as in C | `x[0]` is the first element. In MATLAB and in linear algebra it is number 1. |
| **`x[2:5]`** | elements 2, 3, 4. The end is **not** included. |
| **`x[-1]`** | the last element. In C this would be an error in memory. Here it is allowed, so a wrong index can pass unnoticed. |
| **`/` and `//`** | `7 / 2` is `3.5`, and `7 // 2` is `3`. In C, `7 / 2` is `3`. |
| **`**`** | power: `2**10`. The sign `^` means something else and gives no error. |
| **`and`, `or`, `not`** | words instead of `&&`, <code>&#124;&#124;</code>, `!` |

```python run session=bridge
x = [10, 20, 30, 40, 50, 60]
print(x[0], x[-1], x[2:5])
print(7 / 2, 7 // 2, 2**10, 2^10)
for i in range(3):
    print(i, x[i])
```

Four more things appear in almost every script of this course.

```python run session=bridge
import math                                  # make a library available
from pathlib import Path                     # take one name out of a library

ages = {"Mei": 21, "Jun": 23}                # a dictionary: look up a value by a name
print(ages["Jun"], math.sqrt(16))
print(f"Mei is {ages['Mei']} years old")     # an f-string: values inside a text

squares = [n * n for n in range(5)]          # a list built by a short loop
print(squares)

with Path("README.md").open(encoding="utf-8") as f:   # open a file; it is closed at the end of the block
    print(f.readline().strip())
```

The short loop inside square brackets is called a **list comprehension**. Read it from the middle: "for every `n` in `range(5)`, take `n * n`". Mathematicians write $\{n^2 : n=0,\dots,4\}$.

:::quiz
A friend from a C course writes `average = 7 // 2` in Python and wonders about the result 3. What do you say?
- [ ] Python cannot store 3.5. :: It can. Numbers with a decimal point are of type `float`.
- [x] `//` rounds down to a whole number. Write `7 / 2`. :: In Python the two divisions have two different signs. The mistake gives no error message, only a smaller number.
- [ ] The variable must be declared as `float` first. :: There are no declarations. The type comes from the value.
- [ ] It should be `7 \ 2`. :: The backslash is not a division and gives an error.
:::

## Values have types {#types}

Imagine that you want to find the busiest hour in a data file. The field that looks like a count might arrive in Python as text. The screen displays a sequence of digits either way, so the mistake is hard to spot just by looking at output. A type tells Python what operations have meaning for a value. An integer represents a whole number, a float represents an approximate real number, and a string is a sequence of characters.

The next lines open the data file, read every line as a dictionary, and collect the dictionaries in a list, `rows`.

```python run
import csv
from pathlib import Path

path = Path("data/raw/fremont_hourly.csv")
with path.open(newline="", encoding="utf-8") as stream:
    rows = list(csv.DictReader(stream))
first = rows[0]
print(first)
print(type(first["total"]).__name__)
count = int(first["total"])
print(type(count).__name__)
```

The CSV reader turns each record into a dictionary whose keys come from the header line. A field is returned as a string. The conversion int asks Python to interpret the string as a whole number. Python will raise an error if the string cannot be interpreted that way. Conversion is a decision about the data's meaning, and sometimes you need to handle missing values before converting.

```python run
present = [r["total"] for r in rows if r["total"] != ""]
print(max(present))
print(max(int(value) for value in present))
```

Both calls find a maximum, but they use different rules. Strings are compared lexicographically, one character at a time. Integers are compared by numerical magnitude. This is a dangerous error because both answers look like counts and neither raises an exception. Break the problem into reading, conversion and calculation, and check the type at the boundary between them.

The Boolean type, bool, represents True or False. A comparison such as count > 0 returns a Boolean. Python also has the special value None, often used to represent absence. An empty field is initially the empty string. You may choose to represent it with None after reading. This leaves zero available to mean a measured zero.

```python run
print(bool("0"), bool(0))
print(int("0") == 0)
print("" == None)
```

The truth of a string in a conditional depends on its length. A nonempty string containing a zero is true. Be explicit about whether your condition checks missingness or numerical magnitude.

:::quiz
You compute max on strings representing integer counts. Which change fixes the intended calculation?
- [ ] Put the strings in alphabetical order first. :: Alphabetical sorting still compares characters rather than numerical magnitude, so the string maximum can remain 998.
- [x] Convert valid strings to integers before comparing. :: Convert nonempty fields before max so that 1097 compares numerically with 998 and the larger count wins.
- [ ] Print with an f-string. :: An f-string changes the displayed representation; it does not convert the original list of text fields to numbers.
- [ ] Replace every missing string with zero. :: Replacing missing fields with zero changes their meaning; it also leaves the other fields as strings.
:::

## Collections and slicing {#collections}

You want the counts of one day in order, the count that belongs to one certain hour, and the set of hours that occur at all. These are three different questions, and one kind of container does not answer all of them well.

You often need to store more than one count. A list stores an ordered sequence of values. A tuple also stores an ordered sequence, but its elements cannot be replaced after creation. A dictionary maps keys to values. A set stores distinct hashable values and is useful for membership tests and finding unique values. The choice matters because each structure answers different questions.

```python run
hours = [r["timestamp"][11:13] for r in rows[:6]]
first_pair = (first["timestamp"], int(first["total"]))
print(hours)
print(first_pair)
print(sorted(set(r["timestamp"][11:13] for r in rows)))
```

The list preserves the order in which the rows were read. The tuple holds a timestamp and its associated count. The set of hour strings removes repetition; sorting the set gives a predictable display order. Set iteration order should not be used to define the order of an output table.

List and string indexing starts at zero. A negative index counts backwards from the end. A slice has the form start:stop:step. Its stop is excluded, which makes consecutive slices easy to join without repeating a boundary item. Try changing the start and stop in the displayed example.

:::widget py-slice Follow the slice
Move the start, excluded stop and step sliders, then follow the arrows from indexed hour strings into the output cells. Try stop equal to start to produce an empty slice.
:::

```python run
print(hours[0], hours[-1])
print(hours[1:5:2])
print(first["timestamp"][:10])
print(hours[::-1])
```

A slice of a list produces a new outer list containing references to the selected objects. A slice of a string gives a string. When the step is negative, Python walks backwards, and start and stop have to be chosen accordingly. A missing start or stop uses the relevant default for the direction of the step.

:::predict Will hours[1:5] include the item at index 5?
The stop is excluded. The slice ends at the preceding index. Verify it by printing the length and the slice.
```python run
print(len(hours[1:5]), hours[1:5])
```
:::

Dictionary lookup uses a key, such as total, rather than an integer position. If a key is absent, indexing raises KeyError. The get method can provide a default instead. Choose a default deliberately: a missing key in a required column may indicate a broken file, so you may prefer an error to a quiet default.

```python run
print(first["timestamp"])
print(first.get("weather", "not joined"))
print("total" in first)
```

:::quiz
You read a count of 13 for one hour and later need to add another count to the same hour while tracking other hours separately. Which structure fits?
- [ ] A set of counts. :: A set discards duplicate counts, so repeated measurements would disappear and you could not associate sums with hours.
- [ ] One string. :: A single string merges independent values into text; updating one hour would require parsing the text again.
- [x] A dictionary keyed by hour. :: A dictionary lets you update the sum at key 08 while keeping the accumulated sum for 09 separate.
- [ ] A tuple containing only the hour labels. :: The tuple stores hour labels only, so you cannot retrieve or update the accumulated count for a given hour.
:::

:::exercise Extract the calendar month
Use slicing to extract the month from the first timestamp as an integer. Check the value against the printed timestamp.
---solution---
```python run
print(first["timestamp"], int(first["timestamp"][5:7]))
```
The first timestamp is 2012-10-03 00:00. Characters at indices 5 and 6 are 1 and 0, so the slice returns the string "10", and int converts it to the month October. If you accidentally include index 7, you include a separator and conversion fails. This works for the fixed timestamp format in the file. If other formats are allowed, use a date parser rather than assuming character positions.
:::

## Loops and comprehensions {#loops}

You want to count the missing observations in the file. A loop lets you visit each item and apply the same rule. A for loop assigns each successive item to its loop variable, and executes the indented block for it. Indentation is part of Python's syntax. An incorrectly indented accumulator can reset the count on every iteration.

```python run
missing = 0
for row in rows:
    if row["total"] == "":
        missing += 1
print(missing)
```

The accumulator starts outside the loop. On each iteration it increases only when the condition is true. After the loop it equals the number of matching records. Compare with the following plausible but wrong program.

```python run
for row in rows:
    missing = 0
    if row["total"] == "":
        missing += 1
print(missing)
```

This only tells you about the final row. Resetting the variable destroys the information gathered earlier. A list comprehension is a compact form of a loop used to produce a list. A generator expression resembles it but produces items as they are needed by a consumer such as sum. A filter in either expression limits which items reach the result.

```python run
missing_rows = [r for r in rows if r["total"] == ""]
print(len(missing_rows))
print(sum(r["total"] == "" for r in rows))
```

In the sum, True behaves numerically as one and False as zero. The list version is useful when you need to inspect the matching records later. The generator version is useful when you only need a total. Neither changes the original rows.

A common use of a loop is grouping. To compute the mean count for a particular hour, you need both the sum of valid observations and their count. You cannot divide by the number of all rows if some values were skipped.

```python run
totals = {}
counts = {}
for row in rows:
    if row["total"] == "":
        continue
    hour = row["timestamp"][11:13]
    totals[hour] = totals.get(hour, 0) + int(row["total"])
    counts[hour] = counts.get(hour, 0) + 1
print(totals["08"], counts["08"])
print(round(totals["08"] / counts["08"], 2))
```

The continue statement skips the rest of the current iteration. The dictionary's get method supplies zero as the initial accumulator only when the hour has not been seen yet. This is a zero for the accumulator, not an imputed observation. You can now change the selected hour without rereading the file. An hour with no observations would need separate handling because dividing by zero is undefined.

:::quiz
Why is counts incremented after the missing-value check?
- [x] The denominator must count valid observations. :: Since the numerator excludes missing observations, the denominator must count those same retained rows.
- [ ] Zero observations must always be discarded. :: The condition excludes the empty string; a recorded zero is included and adds one to the denominator.
- [ ] Dictionaries cannot store missing values. :: Dictionaries can store None and empty strings; the issue here is the meaning of the denominator.
- [ ] A Python loop never visits missing rows. :: The loop visits all records including missing totals; the continue statement explicitly skips those iterations.
:::

## Functions and scope {#functions}

Copying the same calculation into several scripts makes it difficult to keep its meaning consistent. A function packages a calculation with a name and explicit inputs. It can return a result to its caller. The caller can then print, store or test that result. Printing inside a function does not return a value to the caller.

```python run
def mean_at_hour(records, hour):
    values = [int(r["total"]) for r in records
              if r["timestamp"][11:13] == hour and r["total"] != ""]
    if not values:
        return None
    return sum(values) / len(values)

answer = mean_at_hour(rows, "08")
print(round(answer, 2))
print(mean_at_hour([], "08"))
```

The parameters records and hour are local names. They exist in the function call. Local variables created by assignment inside the function normally cannot be accessed by the caller. The return statement ends the call and makes the expression available to the caller. If execution reaches the end without return, the result is None.

```python run fail
print(values)
```

This error is useful because it reveals an incorrectly assumed scope. Scope means the region of a program in which a name can be used. A function can read names defined at module level, but this introduces a hidden dependency if those names can change. Prefer parameters for data and configuration.

Type hints describe the expected types. Python ordinarily does not enforce them during calls, so a hint is documentation rather than a data validation rule. The union operator in float | None indicates that either type is a possible return value.

```python run
def safe_mean(values: list[int]) -> float | None:
    return sum(values) / len(values) if values else None

print(round(safe_mean([int(r["total"]) for r in rows[:6]]), 2))
```

The expression before if is selected when the condition is true; the expression after else is selected otherwise. This version expects a list of integer values. It handles absence of observations but relies on the caller to convert values first.

:::quiz
A function prints the correct mean but the caller receives None. What is missing?
- [ ] An import of csv. :: The computation has already succeeded, so an additional import cannot make the caller receive the printed value.
- [ ] A global variable. :: Creating a global would hide the dependency and still would not make the function return the result.
- [ ] A type annotation. :: A type annotation describes an expected result but does not change the implicit return of None.
- [x] A return statement with the mean. :: A return statement passes the computed mean to the caller, allowing it to be stored or tested without reading printed text.
:::

:::exercise Write a function for valid counts
Write a function that receives rows and returns the number of valid totals for a requested hour. Use it to check your denominator.
---solution---
```python run
def valid_count(records, hour):
    return sum(r["timestamp"][11:13] == hour and r["total"] != ""
               for r in records)

print(valid_count(rows, "08"))
assert valid_count(rows, "08") == counts["08"]
```
The function counts 5171 valid hours at 08:00. The earlier accumulator has the same denominator; the assertion compares two implementations of the counting rule. If the function counted empty fields too, it could overstate the denominator. This check helps establish that the mean uses the same observations as the numerator, although both methods still use the same timestamp field and missing-value convention.
:::

## Mutability and aliasing {#alias}

You want to clean a copy of a record without changing the source data in memory. In Python, assignment binds a name to an object. It does not generally copy that object. A mutable object can be changed while keeping its identity. Lists and dictionaries are mutable; strings, integers and tuples cannot have their contents replaced. A tuple can nevertheless refer to a mutable object.

```python run
record = dict(first)
backup = record
backup["total"] = "missing"
print(record["total"], backup is record)
```

The is operator tests object identity. Two names can refer to exactly the same object, which is called aliasing. Equality, expressed with ==, tests value equality and can be true even when two objects are separate.

:::widget py-alias Follow the object behind each name
Choose b = a or b = a.copy(), select a value to append and step through the arrows from each name to its list object. Compare the final contents of a.
:::

```python run
record = dict(first)
backup = record.copy()
backup["total"] = "missing"
print(record["total"], backup["total"])
print(record is backup)
```

This shallow copy makes a new outer dictionary, with references to the same original values. Since the field values are strings, assigning a new string to a key affects only the copied dictionary. A shallow copy is insufficient when the values themselves contain mutable lists or dictionaries.

```python run
group = {"counts": [10, 20]}
copy_group = group.copy()
copy_group["counts"].append(30)
print(group)
```

The outer dictionary was copied, but its nested list is shared. You can explicitly copy the nested list or use deepcopy from the copy module to recursively copy the object structure. Consider whether it is cheaper and clearer to construct only the fields needed for your calculation. A large dataset may consume substantial memory if you copy every record unnecessarily.

:::quiz
Given a = [10, 20], you want to append 30 to b without changing a. Which operation makes the outer list independent?
- [ ] b = a :: Assignment binds both names to one list, so appending through b also changes the contents seen through a.
- [x] b = a.copy() :: The copy makes a second outer list, so appending through b leaves a unchanged; nested mutable items may still be shared.
- [ ] b.append(a) :: Appending a inserts a reference to the entire original list into b, rather than copying its individual elements.
- [ ] a == b :: Equality compares contents and creates no new list, so a later append can still affect both names.
:::

## Files, paths and exceptions {#files}

A script that runs on your computer can fail on your partner's because the path was written for one person's home folder. Use pathlib.Path to express file paths in a platform-independent way. The slash operator joins path components. A relative path is interpreted from the current working directory.

```python run
raw = Path("data") / "raw"
weather = raw / "weather_daily.csv"
print(weather.is_file())
with weather.open(newline="", encoding="utf-8") as stream:
    reader = csv.DictReader(stream)
    print(next(reader))
```

The with statement closes the stream when execution leaves the block, even if an exception occurs. Specifying newline="" allows the CSV module to handle newline conventions itself. A CSV reader understands quoted fields that could contain commas, so splitting a row with line.split(",") is a poor general CSV parser. The reader is an iterator; calling next returns its next record and advances it.

An exception is an event that interrupts the normal flow when Python cannot complete an operation. A traceback gives the chain of calls leading to an exception. Read it from the bottom: the exception type and message identify the immediate failure. Then look upward for the last line of your own code involved in the failure. You might need to examine the caller to understand how an invalid value got there.

```python run fail
int("")
```

In an ordinary script Python prints a full traceback. Here is the same error caught only for display, with the call chain retained.

```python run
import traceback

def read_count(text):
    return int(text)

def report_count():
    return read_count("")

try:
    report_count()
except ValueError:
    print(traceback.format_exc())
```

Start at ValueError and move upwards to read_count. The outer function report_count passed an empty string to it. In your editor, use the filename and line number to jump to the statement. Check the value received by read_count before deciding where to fix the code. The caller might need to identify missing observations, or the parser might need to accept them explicitly.

The ValueError indicates that the operation accepts a string, but that string has no valid integer representation. A TypeError can indicate that the operation does not support the supplied type. A FileNotFoundError indicates that an attempted file access did not find the path.

```python run fail
Path("data/raw/missing.csv").read_text()
```

Do not catch every exception and replace its result with zero. That can turn a broken path, wrong column or ill-formed value into plausible numerical output. Catch a specific exception where you have a defensible response.

```python run
def parse_total(text):
    if text == "":
        return None
    try:
        return int(text)
    except ValueError as error:
        raise ValueError(f"Invalid count field: {text!r}") from error

print(parse_total("0"), parse_total(""))
```

The raise statement creates an exception. The from clause preserves the underlying cause. The f-string puts the value of an expression inside braces into the surrounding text. The !r conversion displays a representation with visible quotes for strings, so you can distinguish an empty string from a blank-looking output. A colon introduces formatting, such as .2f for two digits after the decimal point.

```python run
print(f"Mean at 08:00 = {answer:.2f}")
```

Formatting changes the displayed string. The variable answer remains a float and can still be used in calculations at its original precision.

:::quiz
A traceback ends with KeyError: 'totl'. What should you inspect first?
- [ ] Reinstall Python. :: Python executed the dictionary lookup and identified a missing key; reinstalling it would leave the spelling error.
- [ ] Round the values. :: Rounding concerns numeric values, but the requested key does not exist, so no number has been retrieved.
- [x] The dictionary keys and spelling of the lookup. :: Compare the requested totl with the available total key and correct the spelling before converting the field.
- [ ] Add a broad except clause. :: A broad exception handler could replace the missing field with a misleading value, hiding the broken column name.
:::

## Modules, small classes and tests {#modules}

When your analysis grows, you want to import a function into another script or test without automatically repeating the whole analysis. A module is a file of Python definitions and statements that can be imported. Top-level statements execute when the module is first imported in an interpreter. The special variable `__name__` equals `"__main__"` when the file is run as a program. See [Python’s main-module documentation](https://docs.python.org/3/library/__main__.html).

Create the following file inside the existing src folder of bridge-lab. The name must be hour_mean.py so that the import in the test below resolves to this file.

```python title="src/hour_mean.py"
def safe_mean(values: list[int]) -> float | None:
    if not values:
        return None
    return sum(values) / len(values)


def main():
    print(safe_mean([10, 20]))


if __name__ == "__main__":
    main()
```

From the project root run:

```bash
uv run python -m src.hour_mean
```

The command runs the module as a program and prints 15.0. The same file can also be imported through its module path, src.hour_mean.

When you import the module, the function definitions become available, but the guarded main call does not run. This lets tests import functions without saving plots or printing unrelated output. The module path tells Python where to find the definitions; the guard controls whether the demonstration runs after those definitions have been loaded. These solve distinct problems. Use the project root when running course commands so that the module path and data paths resolve correctly.

A class groups state and operations into objects. You only need enough of this idea to read scikit-learn code. An instance is an object created by calling a class. Its attributes are names attached to the object, and its methods are functions that receive the instance as their first argument, conventionally called self.

```python run
class MeanModel:
    def fit(self, values):
        self.mean_ = sum(values) / len(values)
        return self

    def predict(self, labels):
        return [self.mean_ for _ in labels]

model = MeanModel()
model.fit([int(r["total"]) for r in rows[:6]])
print([round(value, 2) for value in model.predict(["next hour", "later hour"])])
```

This toy estimator predicts the same number for every input. The fit method learns a mean from the values it receives and stores it as an attribute. The predict method uses that learned state. This pattern prepares you to read estimators later in the course. A shared model object can be changed by a later fit call, so if you compare models, use independent instances. Here the fit method requires at least one value; predict requires fit to have succeeded first.

The next step is to write a test that can distinguish correct results from plausible wrong results. Use an assertion to express a condition that must hold. Python raises AssertionError if the condition is false in ordinary execution. A test should include a case where you already know the answer independently.

```python run
assert safe_mean([10, 20]) == 15
assert safe_mean([]) is None
assert parse_total("0") == 0
assert parse_total("") is None
print("Checks passed")
```

The empty case matters because many programs silently divide by zero or replace an absent mean with a measured zero. If you test a mean derived from floating-point calculations, you may need a tolerance instead of exact equality. Use a tolerance chosen for the numerical scale and intended precision of the calculation.

Pytest discovers test functions and reports failures. Create the second file, tests/test_hour_mean.py, alongside the existing snapshot tests. It imports the actual function from the first file.

```python title="tests/test_hour_mean.py"
from src.hour_mean import safe_mean

def test_empty():
    assert safe_mean([]) is None

def test_average():
    assert safe_mean([10, 20]) == 15
```

Then run these two tests from the root of bridge-lab. Both should pass. The first checks the absence of a mean for an empty list, while the second checks the independently calculated mean of 10 and 20.

```bash
uv run pytest -q tests/test_hour_mean.py
```

A passing test says that the cases you checked agree with your assertions. It may miss cases you did not consider. A test whose expected answer was produced by copying the same incorrect algorithm can also pass. Use known examples and alternative calculations when possible.

:::exercise Check the model's behaviour
Test whether MeanModel predicts a constant learned from the supplied values. Use a small list of counts with an independently known mean.
---solution---
```python run
model = MeanModel().fit([10, 20, 30])
assert model.predict(["a", "b"]) == [20, 20]
print("Constant prediction checked")
```
The values sum to sixty and the list contains three entries, so their mean is twenty. Both predictions are twenty because the estimator ignores the labels and uses the state learned by fit. Try re-fitting on a list with a different mean; the prediction should change even for the same labels. This is a useful check of stateful behaviour, but the test says nothing about forecasting accuracy on unseen bridge observations.
:::

:::quiz
You import safe_mean in the test file. Why guard the main function with `if __name__ == "__main__":`?
- [ ] To prevent Python from defining functions. :: Import still defines the functions, so the guard allows your tests to call them while skipping the main action.
- [ ] To validate all types automatically. :: The main guard compares a module name; it does not check parameter types or validate any data.
- [ ] To ensure all tests pass. :: The guard controls when main runs; a wrong arithmetic formula will still fail a test when called.
- [x] To avoid running the script's main actions on import. :: Tests can import definitions without triggering plot generation or file writes from the guarded main function.
:::

## Common mistakes and reference {#reference ref}

When debugging, shrink the example until you know the answer. Try a short list, print the types and inspect the group membership. Use a failing assertion when you have a specific expectation. The table below gives a compact reference for the errors you met on this page.

| Symptom | Check |
|---|---|
| Wrong maximum | Are the values strings or integers? |
| Missing denominator | Are invalid counts excluded consistently? |
| List changes unexpectedly | Do two names refer to the same object? |
| NameError | Is the variable in scope? |
| KeyError | Does the dictionary contain that exact key? |
| FileNotFoundError | What is the current working directory? |
| None returned by function | Is there a return statement on each relevant path? |
| Calculation runs on import | Is the main action guarded? |

:::quiz
The same calculation gives different results after you modify a copy of the input list. What test could diagnose this?
- [x] Compare object identities and contents before and after mutation. :: Inspect identity at the outer and nested levels, then compare before and after values to locate the shared object.
- [ ] Print the mean with fewer digits. :: Rounding hides the numerical symptom without identifying which shared object was changed by the mutation.
- [ ] Change the file path. :: Changing a file path cannot repair an alias between two objects already loaded into the interpreter.
- [ ] Ignore the first result. :: Discarding the first result hides the unexpected state change; inspect the objects to find out which input changed.
:::

:::cards
- int :: Whole-number type.
- float :: Type for approximate real-valued calculations.
- str :: Immutable sequence of characters.
- bool :: True or False.
- None :: Special value often used to represent absence.
- List :: Mutable ordered sequence.
- Tuple :: Immutable ordered sequence of references.
- Dictionary :: Mapping from hashable keys to values.
- Set :: Collection of distinct hashable elements.
- Slice :: Selection specified by start, excluded stop and step.
- Scope :: Region in which a name can be used.
- Alias :: Another name referring to the same object.
- Shallow copy :: New outer container sharing references to its items.
- Exception :: Event interrupting normal execution.
- Traceback :: The chain of calls leading to an exception.
- Module :: Python file containing importable definitions and statements.
- Method :: Function associated with an object or class.
- Assertion :: Check that a condition holds, raising an error when false.
:::
