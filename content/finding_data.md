# Colab, Kaggle and finding data

You can find a data file in seconds, but deciding whether you can use it for a scientific question takes longer. This chapter helps you choose a computing environment, find a source, read its documentation and preserve a reproducible snapshot. You will examine the course data, simulate the effect of repeatedly submitting models to a leaderboard and practise retrieving paged records from an application programming interface (API). Keep the worksheet at the end for your next research project. The goal is to select a data set whose origin, licence, measurement process and limitations you can explain to another person.

## Where to compute {#compute}

Your script is slow, and a classmate tells you to move it to a free notebook in the cloud. Before you move, find out whether the laptop is really the limit. Moving costs time, and a hosted machine can disappear in the middle of your work.

A laptop is sufficient for many tabular data tasks. Before asking for a faster machine, measure the size of the input and determine whether your method actually needs more memory or computation. Loading the complete bridge snapshot is a modest operation compared with training a large neural network.

```python run
from pathlib import Path
from src.bridge import load_hourly
d = load_hourly()
print("file bytes",Path("data/raw/fremont_hourly.csv").stat().st_size)
print("dataframe bytes",d.memory_usage(deep=True).sum())
print(d.dtypes)
```

The in-memory representation differs from the file representation. For example, a parsed timestamp stores a machine-readable number rather than its original text. A large intermediate join (two tables combined by matching the rows that have the same key, see [Joins](numpy_pandas.html#joins)) or array may require considerably more memory than the source file. Measure those intermediate objects when deciding which hardware you need.

[Google Colab](https://colab.research.google.com/) is a hosted notebook environment. It offers free access to computing resources, subject to availability, including accelerators (graphics processors, GPUs, which make some computations faster, for example training neural networks). The [official FAQ](https://research.google.com/colaboratory/faq.html) explains that usage quotas, idle timeouts and available hardware vary. A runtime (the temporary machine that runs the code of a notebook) can disappear, and even a paid plan does not assure specific hardware availability. Save your notebook and your completed findings somewhere persistent. Sharing a notebook does not automatically share its runtime files or installed libraries.

When you open a notebook from another researcher, read every cell before executing it. An installation cell or shell command can run arbitrary code. If you connect your private cloud storage, notebook code may gain access to its contents. A notebook should be reproducible from a fresh runtime rather than depending on variables left over from earlier experiments. Restart the runtime and execute all cells in order to check this.

For the course project, prefer the locked local environment (the library versions fixed by the lock file, see [Environments](week1.html#uv)). A hosted notebook is useful for a short experiment or a machine whose local installation is unavailable. Preserve a copy of your source data and record relevant package versions. If you lack an internet connection, use the frozen snapshot in the course project and run the same calculations locally.

## Where to find measurements {#sources}

The best starting point depends on the scientific question. If you want to know how residents travel in a city, a collection maintained by the city's transport authority may include the measurement definitions and location descriptions you need. If you want to compare classification methods, a repository with a documented benchmark (a shared task on which many methods are compared) and existing research may help you locate relevant tasks.

| Source | What to look for | Check before use |
|---|---|---|
| [Kaggle datasets](https://www.kaggle.com/datasets) | Shared data collections | Original provider and rights |
| [Kaggle competitions](https://www.kaggle.com/competitions) | Prediction tasks | Rules, scoring and allowed data |
| [UCI Machine Learning Repository](https://archive.ics.uci.edu/) | Benchmark data | Measurement and citation information |
| [Hugging Face datasets](https://huggingface.co/datasets) | Data for machine learning | Dataset card, revision and restrictions |
| [Seattle Open Data](https://data.seattle.gov/) | Local government measurements | Agency, schema and coverage |
| [Taiwan government open data](https://data.gov.tw/) | Public administrative records | Licence, field meanings and dates |
| [Google Dataset Search](https://datasetsearch.research.google.com/) | Discovery across repositories | Follow the result to its actual source |

A search engine helps locate a data set but does not certify its quality. A repository may contain a copy that is older than the original, or a transformed version with undocumented changes. Download the original when possible and compare the copy's schema (its columns and their types) and version with the provider's description.

A large public data set is often a convenience sample, which means the records were available through a particular process rather than randomly selected from the population you want to study. A bridge counter measures crossings at one location. It cannot estimate the fraction of all Seattle residents who cycle without additional information about routes, repeat crossings, residents and visitors. More hours improve coverage of that bridge, but they cannot supply information about locations that were never measured.

Ask what each row represents. A hospital data set might contain visits, admissions, procedures or patients. A person could have multiple records, so splitting records randomly can place the same person in both training and evaluation sets ([Cross-validation](week5.html#cv) explains why these two sets must stay separate). A traffic counter can include repeated crossings by the same traveller. Its recorded counts alone do not reveal how many distinct people crossed.

## Competitions and leaderboards {#competition}

You submit a model, change a small detail and submit again, and after fifty submissions the score has risen a lot. Did the model improve, or did you learn the particular questions of this scoreboard? This section shows that the score can rise when nothing has improved.

A competition defines a task, a loss (the rule that says how bad a prediction is, see [Loss](week5.html#loss)) and submission rules. The leaderboard ranks submitted predictions by a score. That creates a useful common comparison, but the score is an estimate from a particular sample of outcomes. When you choose your next model after looking at the leaderboard, the sample has influenced your decisions.

In the following artificial example, all models have identical population accuracy (the share of correct answers over all possible cases, not only the scored ones). Their observed scores differ because the public and private evaluation samples contain independent noise. Choose the model with the best public score and measure its private score. In the code, each score is the share of 200 test questions answered correctly when every question is answered correctly with probability 0.7. One row of `public` holds the scores of $n$ models in one contest, and 3000 contests are simulated.

```python run
import numpy as np
rng = np.random.default_rng(2027)
for n in [1,10,100]:
    public = rng.binomial(200,.7,size=(3000,n))/200
    private = rng.binomial(200,.7,size=(3000,n))/200
    i = public.argmax(axis=1)
    row = np.arange(len(i))
    print(n,round(public[row,i].mean(),3),round(private[row,i].mean(),3))
```

:::widget find-leaderboard Selecting a simulated leaderboard winner
Increase the submission budget and compare the selected public score with the same candidate's independent private score.
:::

Each printed line shows the number of models, the mean public score of the chosen model and its mean private score over the 3000 contests. The public score improves with more submissions even though the true accuracy stays fixed. The private score does not improve in expectation (on average over many repetitions). An estimate is called unbiased when this average equals the true value. The simulation assumes independent score fluctuations between candidates and independent evaluation samples. Real submissions may be strongly correlated and have genuinely different accuracies. The example isolates the selection effect.

:::predict Would you expect the best public score to be an unbiased estimate of the selected model's true accuracy?
In this experiment the maximum favours upward fluctuations. The independent private score has the correct expected value because the private sample did not participate in selection.
:::

A private test set should remain private until the modelling choices are complete. Read a competition's rules before using outside data. External sources may include test labels or measurements collected after the prediction deadline. Even if using those values is technically possible, it changes the evaluation question. A strong competition result is evidence about the competition's task and metric. To infer benefits in a real application you need a representative evaluation and an understanding of the decision cost.

:::exercise Estimate the leaderboard optimism
Calculate the mean gap between public and private score when choosing from a larger set of candidates with identical true accuracies.
---solution---
```python run
a = rng.binomial(200,.7,size=(3000,50))/200
b = rng.binomial(200,.7,size=(3000,50))/200
i = a.argmax(axis=1)
print(round(np.mean(a[np.arange(len(i)),i]-b[np.arange(len(i)),i]),4))
```
The observed gap measures selection optimism in this simulated contest. Repeating the experiment with more correlated model errors would generally reduce the number of effectively distinct opportunities for a favourable score. The result does not establish the size of the effect for any particular real competition.
:::

## Rights and responsibility {#rights}

You find the perfect table on a website, build your project on it and put the project on GitHub. Then you learn that you were not allowed to share the data. Check before you build.

A file that is accessible on the internet may still be subject to copyright, database rights, contractual terms or privacy restrictions. Read the rights statement at the original provider. A licence is a grant of specified permissions under specified conditions. Record its version and link. If there is no licence, do not assume that redistribution is permitted.

| Licence | Main question to ask |
|---|---|
| [CC0](https://creativecommons.org/publicdomain/zero/1.0/) | Is the material covered by the public-domain dedication? |
| [CC BY](https://creativecommons.org/licenses/by/4.0/) | Can you give appropriate attribution, link the licence and indicate changes? |
| [CC BY-NC](https://creativecommons.org/licenses/by-nc/4.0/) | Is the intended use non-commercial under the licence? |
| [ODbL](https://opendatacommons.org/licenses/odbl/1-0/) | Does public use or sharing trigger attribution or share-alike obligations (sharing your version under the same terms) for the database? |

The rights over database structure and contents may differ. Photographs or text in a database may have their own restrictions. A licence also cannot grant rights the provider does not possess. You need to check whether the publisher actually has authority to make the grant. For a report, include the name of the creator or agency, the source URL, the applicable licence, the download date and a description of changes. Keep that information even when the licence does not require attribution; it helps another scientist find the measurements.

Personal data concern identifiable individuals. Removing names is often insufficient to prevent identification because combinations of time, location and other attributes can identify a person. For example, a sequence of precise locations can reveal a regular journey between home and work. Aggregation (publishing sums or averages of groups in place of single records) can reduce exposure, but even aggregate values may reveal sensitive information when groups are small. Use only the fields needed for your question. Follow the rules of your institution for collection, storage and sharing. Do not send personal records to a hosted notebook or coding agent merely because the service makes analysis convenient.

A datasheet is a structured description of the motivation, composition, collection, processing and intended uses of a data set. Read the original measurement definitions carefully. The course bridge data include component columns whose directional descriptions in the source documentation disagree. This limits the interpretation of a directional difference. You can still use the column names and compare recorded totals without assigning an unsupported meaning to a direction.

## Retrieve and freeze data {#retrieve}

A service often sends a large table in several pieces. If the source changes while you collect the pieces, your copy can contain a row twice or miss one, and nothing warns you. Later a classmate downloads the data again and gets other numbers than you did, unless you kept the exact file.

An API allows a programme to ask a service for a selected set of records. A large result can be divided into pages. You need ordering, a stopping condition and a check for duplicates. Offset pagination requests a specified number of records after skipping an earlier portion. If new records appear between requests, rows can be repeated or skipped. A fixed snapshot or stable key-based cursor is preferable. A key is a value that identifies one record, such as the timestamp, and a cursor asks for the records that come after the last key you received.

:::widget find-paging Offset and cursor after insertion
Insert records before the first page and compare the next page fetched by position with the next page fetched using the last observed key.
:::

The city's endpoint uses query parameters (the settings after the `?` in the address). The following example illustrates a bounded date query with ordered pages. Run it only when you need a fresh independent collection; it does not overwrite the course data.

```python
import json
from urllib.request import urlopen
from urllib.parse import urlencode

endpoint = "https://data.seattle.gov/resource/65db-xm6k.json"
rows = []
limit = 500
offset = 0
while True:
    query = {
        "$where": "date >= '2019-01-01T00:00:00' and date < '2019-02-01T00:00:00'",
        "$order": "date,:id",
        "$limit": limit,
        "$offset": offset
    }
    with urlopen(endpoint + "?" + urlencode(query), timeout=30) as r:
        page = json.load(r)
    rows.extend(page)
    if len(page) < limit:
        break
    offset += len(page)
print(len(rows))
```

See the [Seattle dataset](https://data.seattle.gov/d/65db-xm6k) and [Socrata API documentation](https://dev.socrata.com/docs/queries/offset.html) for the query interface. The script is a retrieval example, not a live result. A production download should also handle temporary service failures with bounded retries, respect rate limits and verify that the returned records cover the request. A partial response should never replace a valid complete snapshot.

The course's `data/fetch_snapshot.py` is in the website repository. It requests a fixed date range from Seattle, selects the count columns and uses a large limit with stable ordering. It separately requests daily weather from the Open-Meteo archive and writes both CSV files into the course starter project. It records the dates and SHA-256 file digests in a manifest (a digest, or hash, is a short fingerprint computed from every byte of a file, and the manifest is the file that lists them). Do not regenerate your raw course data to work through this exercise. The upstream source can be edited after the snapshot was collected. A rerun may produce different bytes.

```python run
import hashlib
import json
raw = Path("data/raw")
meta = json.loads((raw/"SNAPSHOT.json").read_text())
for name,expected in meta["files"].items():
    actual = hashlib.sha256((raw/name).read_bytes()).hexdigest()
    print(name,actual==expected)
```

```python run
import pandas as pd
jan = d[d.timestamp.dt.to_period("M").astype(str).eq("2019-01")]
expected_jan = pd.date_range("2019-01-01","2019-01-31 23:00",freq="h")
assert len(expected_jan) == 744
assert jan.timestamp.is_unique
assert len(expected_jan.difference(jan.timestamp)) == 0
assert len(jan) == 744
print("January 2019 labels:",len(jan),"expected:",len(expected_jan))
```

### Completed rights worksheet for this course

| Field | Seattle counts | Open-Meteo weather |
|---|---|---|
| Provider | City of Seattle | Open-Meteo historical archive |
| Rights | Public domain, as declared on the [dataset page](https://data.seattle.gov/Transportation/Fremont-Bridge-Combined-Bicycle-and-Scooter-Counte/65db-xm6k) | [CC BY 4.0](https://open-meteo.com/) |
| Intended use | Classroom analysis of recorded crossing counts | Classroom analysis of weather covariates |
| Transformations | Select timestamp and count columns, rename fields and retain local time labels | Select daily temperature, precipitation and wind variables; rename columns |
| Retrieval date | Unknown: the manifest records coverage dates, not download date | Unknown: same limitation |
| Version | SHA-256 of the frozen count file in the manifest above | SHA-256 of the frozen weather file in the manifest above |
| Decision | Use with source acknowledgement | Use with attribution, licence link and description of changes; check [API usage terms](https://open-meteo.com/en/pricing) separately before making new automated requests |

Example attribution for a derived report: recorded crossing counts from the City of Seattle's Fremont Bridge data set (public domain); daily weather from Open-Meteo under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Selected fields were renamed and hourly counts were joined to daily weather by calendar date. The precise file versions are the manifest digests. The original retrieval date is unavailable; record it when collecting a new snapshot.

A matching digest shows that these bytes equal the recorded snapshot bytes, assuming the expected digest is trusted. It does not establish that the measurements are correct. Keep source metadata with the digest so you can trace the file back to the actual provider and query.

:::exercise Check coverage
Determine the first and last timestamps, count repeated timestamps and compare the row count with the number expected from the apparent hourly grid.
---solution---
```python run
import pandas as pd
t = d.timestamp
expected = pd.date_range(t.min(),t.max(),freq="h")
print(t.min(),t.max(),len(t),t.duplicated().sum(),len(expected))
print("absent labels",len(expected.difference(t)))
```
The checks establish coverage of timestamp labels in the frozen table. They do not establish coverage of physical hours because local daylight-saving transitions complicate the mapping between time labels and real elapsed time. Inspect missing count values and the source's convention before aggregating.
:::

:::exercise Simulate offset paging
Use a small invented ordered sequence. Read a page, insert a new record at the beginning and fetch the next page using the original offset.
---solution---
```python run
records = ["b","c","d","e"]
first = records[:2]
records.insert(0,"a")
second = records[2:4]
print(first,second,first+second)
```
The changed list makes the next offset point at a previously seen record. A stable cursor based on the last record's unique key avoids this particular duplication, but changes to existing records can still undermine snapshot consistency. Record the retrieval time and seek a versioned export when exact consistency matters.
:::

## A worksheet for your next project {#worksheet}

Complete this worksheet before fitting a model. Check each answer in the source documentation.

| Question | Evidence to record |
|---|---|
| What question will the data answer? | Target population, quantity and decision |
| What is a row? | Entity, time interval, measurement procedure |
| Who collected it and why? | Original provider and purpose |
| What is missing? | Missing values, unobserved entities and coverage |
| Can you use and share it? | Licence version, attribution and restrictions |
| Does it contain personal information? | Necessary fields, access and retention |
| What version did you retrieve? | Date, query, file hash and revision |
| How will you evaluate a model? | Split by time, group or independent sample as appropriate |
| What could refute your claim? | A small diagnostic or independent measurement |

Avoid selecting a data set entirely because it has many rows or columns. First examine whether the outcome responds to the question you intend to ask. A high score on a poorly defined task may be less useful than a simple summary of a well understood measurement. When you cannot answer a worksheet question, record it as an unresolved assumption and decide whether it prevents the proposed use.

:::quiz
You share a Colab notebook whose runtime contains a manually downloaded file. What should your partner expect?
- [x] They need their own copy of the file. :: Sharing notebook cells does not automatically transfer the runtime filesystem and its manually prepared files.
- [ ] They inherit every runtime variable. :: Execution state belongs to a runtime rather than the shared notebook document.
- [ ] They receive a guaranteed accelerator. :: Hosted hardware availability varies and notebook sharing does not guarantee a device.
- [ ] They can reproduce results without running cells. :: Saved outputs do not demonstrate that the computation can execute in a fresh environment.
:::

:::quiz
A copy on a repository has no licence and no provider identified. What should you do before redistribution?
- [ ] Assume the file is CC0. :: Public accessibility does not establish a public-domain dedication by the rights holder.
- [x] Trace it to the original source and rights. :: You need evidence of permission and authority before sharing the copied material.
- [ ] Rename it. :: A filename change does not alter the underlying rights to the material.
- [ ] Cite the search engine only. :: Discovery information does not identify the original collector or applicable licence.
:::

:::quiz
All simulated candidates have equal true accuracy. You choose the one with the highest noisy public score. What happens on average?
- [ ] The true accuracy increases. :: The assumption fixes true accuracy for every candidate, including the selected one.
- [ ] The private score must equal the public score. :: Independent evaluation noise means observed scores need not coincide.
- [x] The public score is optimistic. :: Selecting the maximum favours positive noise even though individual estimates are unbiased.
- [ ] The public sample grows. :: Comparing more submissions does not create more independent evaluation observations.
:::

:::quiz
A bridge counter records crossings without identifying travellers. Can you estimate the number of distinct people directly?
- [ ] Yes, count rows. :: Each row describes a measurement interval rather than an identified person.
- [ ] Yes, sum counts. :: Repeat crossings by the same traveller make a sum different from a person count.
- [ ] Yes, use only weekdays. :: Restricting the calendar does not identify repeat travellers within those days.
- [x] No, additional identification information is needed. :: The aggregate measurements do not distinguish repeat crossings from distinct travellers.
:::

:::quiz
You download an ordered API page and a new record appears before it. What can offset pagination do?
- [x] Repeat or skip records. :: The positional meaning of an offset changes when the source order changes between requests.
- [ ] Automatically freeze the source. :: An offset is a query parameter and provides no snapshot isolation guarantee.
- [ ] Guarantee unique rows. :: A later page can begin at a record you have already received.
- [ ] Prove record accuracy. :: Pagination controls retrieval and does not validate the source measurements.
:::

:::quiz
Your local file hash matches a trusted snapshot manifest. What have you established?
- [ ] The sensor worked perfectly. :: Byte identity is consistent with any measurement defects already present in the snapshot.
- [x] The file matches the recorded bytes. :: The digest supplies evidence of integrity relative to that manifest, subject to its trustworthiness.
- [ ] The licence permits every use. :: Permissions depend on rights statements rather than file contents or their digest.
- [ ] The remote source has never changed. :: The current remote data may differ even though your local file remains identical.
:::

:::quiz
A travel table removes names but contains precise trajectories. What privacy issue remains?
- [ ] None, because names are absent. :: Locations and times can jointly reveal identity without explicit names.
- [ ] Only file size. :: Storage size does not determine whether an individual's trajectory is identifiable.
- [x] Re-identification through other attributes. :: Repeated locations may reveal a particular person's home, workplace or regular journeys.
- [ ] Only the choice of statistical metric. :: A metric cannot remove identifying information retained in raw records.
:::

:::quiz
A CC BY data set will be adapted and redistributed. Which action follows from its attribution condition?
- [ ] Remove every source reference. :: This makes the required creator acknowledgement unavailable to downstream readers.
- [ ] Claim the underlying observations as your own. :: The licence grants permissions subject to conditions rather than transferring authorship.
- [ ] Cite only your modified filename. :: A local name does not give appropriate attribution or the applicable licence.
- [x] Provide appropriate credit, licence and changes. :: The attribution information connects the adaptation to the creator and applicable terms.
:::

## Key terms {#terms ref}

:::cards
- Runtime :: Environment executing notebook code.
- Benchmark :: Shared task for comparing methods.
- Leaderboard :: Ranking based on submitted results.
- Selection optimism :: Favourable evaluation noise selected through comparison.
- Provenance :: History and origin of measurements.
- Licence :: Permissions granted under specified conditions.
- Datasheet :: Structured account of a data set and its uses.
- Personal data :: Information concerning identifiable individuals.
- API :: Interface for programme-based requests.
- Pagination :: Retrieving results in successive portions.
- Snapshot :: Fixed version of a collection.
- Digest :: Hash identifying particular file bytes.
:::
