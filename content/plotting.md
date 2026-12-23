# Plots that tell the truth

A chart is a calculation followed by a visual representation. You will learn to choose the calculation and the visual form together. Open the bridge project and run each example in order. Start by naming the question, the observation unit and the quantity that each mark represents. Check the underlying numbers before interpreting the picture. You will compare alternative views of the same counts, spot misleading scales, and build a figure another student can reproduce. A good figure should let a reader understand the evidence without having to ask you what you did.

## Match the chart to the question {#questions}

You are asked whether rain reduces cycling, and you draw the daily counts as a line over fourteen years. The picture is correct and it answers a different question: when traffic changed, not what rain does. Choose the chart after you have written the question.

A table of hourly observations contains time, count and channel. If you want to see the evolution over time, connect observations in chronological order. If you want to see how rain and counts vary together, use a scatter plot, which draws one point for each pair of values. If you want to study the distribution of counts, that is, which values occur and how often, use a histogram or a box plot. Both are explained in [Distributions and relationships](#distributions). A bar chart compares summaries across named categories, while small multiples repeat a chart for different groups. A heatmap represents values of a table using colour.

| Question | Chart | Mark |
|---|---|---|
| When did traffic change? | Line | Measurement at a date |
| Is traffic associated with rain? | Scatter | One day |
| How variable are daily counts? | Histogram | Number of days in an interval |
| How do days of the week differ? | Box | Middle value and spread of a group |
| Which day has the largest mean? | Bar | Mean count |
| How does traffic depend on hour and weekday? | Heatmap | Mean count within a group |

A chart is already making choices about data. A daily mean weights every observed day equally, while an hourly mean weights every valid hour equally. A period with missing observations can change the relationship between them. When you draw one mark per month, decide whether it represents a sum, a mean or a median. The median is the middle value: half of the observations lie below it. These quantities differ even when the same data are used. A reader should be able to infer the exact calculation from the labels and caption.

```python run
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from src.bridge import load_hourly, load_weather, daily_totals
h = load_hourly()
d = daily_totals(h)
d = d.merge(load_weather(), on="date", validate="one_to_one")
print(d.head().to_string(index=False))
```

The helper computes partial daily totals when some hours are missing. For this chapter we retain only days with no missing recorded counts, and keep the suspicious period of zeros visible until we explicitly discuss it. This conservative rule excludes some daylight-saving days as well as actual sensor gaps. It is a choice about coverage, and should be recorded in a caption when it affects a result.

```python run
clean = d.loc[d.hours_missing.eq(0)].copy()
print("Excluded days:", len(d)-len(clean))
print(clean.date.min(),clean.date.max())
```

:::quiz
Which chart best answers whether a daily count tends to be low on rainy days?
- [ ] A pie chart of daily counts. :: It obscures the pairing of rain with each individual day.
- [x] A scatter plot with rain and daily count as coordinates. :: Each point preserves the joint observation, allowing you to inspect the association.
- [ ] A histogram of rain alone. :: It shows how often each amount of rain occurs. No count appears in it, so it cannot show whether wet days have low counts.
- [ ] A bar chart of year totals. :: It aggregates away the day-level pairing needed to address the question.
:::

## Figures and axes {#matplotlib}

You draw two plots side by side, add a title, and the title lands on the wrong plot. This happens when the code does not say which drawing area a command is meant for.

Matplotlib is the Python library that draws the figures on this page. It calls the whole drawing a Figure. An Axes is an individual plotting area with its own coordinate system, labels and marks. A figure can contain many Axes. Use the object-oriented interface so that each method has an explicit destination. This prevents an accidental change to the wrong panel when you add a second plot.

```python run fig
monthly = clean.set_index("date").total.resample("MS").mean()
fig, ax = plt.subplots(figsize=(8,3.6))
ax.plot(monthly.index,monthly)
ax.set(xlabel="Month",ylabel="Mean recorded count per day",
       title="Fremont Bridge, monthly means of daily totals")
fig.tight_layout()
```

This line shows monthly averages of complete recorded days. A line connects adjacent values, which suggests continuity between them. The observations are discrete calendar aggregates, so each connecting segment is a visual guide. It does not provide knowledge of intermediate days. If a month is absent, reindex to the complete calendar and leave its value missing so the line breaks there. Connecting across a missing interval can falsely suggest that you measured a steady transition.

:::quiz
Where should you set the y-axis label of a particular panel?
- [x] On that panel's Axes. :: The Axes owns the coordinate system and the label describes the plotted quantity.
- [ ] On the input DataFrame. :: A column name may be used as a label but does not change the chart directly.
- [ ] On the Figure's size setting. :: Figure size controls physical dimensions rather than the meaning of coordinates.
- [ ] On every line and point individually. :: A line can carry a label for the legend, which names that line. The label of the y-axis describes the scale that all lines of the panel share, so it is set once on the Axes.
:::

## Distributions and relationships {#distributions}

One number, such as an average, can be the same for two very different sets of days. If you report the number without looking at the days, you cannot know which of the two you have. Before you summarise the days, look at all of them.

The same holds for two quantities. A correlation coefficient is a single number between -1 and 1 that says how closely two quantities follow a straight line. A scatter plot can show patterns that this one number hides. Each point represents a day. Rain is nonnegative and often zero, so many points overlap on the vertical line at zero precipitation. Transparency makes dense regions easier to see, but cannot guarantee that the visual darkness is proportional to the number of points. For a precise count use a table or an explicitly binned frequency chart.

```python run fig
fig, ax = plt.subplots(figsize=(8,3.6))
ax.scatter(clean.precip_mm,clean.total,s=9,alpha=.25,color="#0072B2")
ax.set(xlabel="Daily precipitation (mm)",ylabel="Recorded count per day",
       title="Complete recorded days")
fig.tight_layout()
```

A histogram divides the measurement axis into intervals called bins. The bar height can represent the number of observations inside each interval. With equal-width bins, the shape is easy to interpret. With unequal widths, use probability density if you want the area of each bar to represent relative frequency, which is the share of all observations that fall in the bin. A density is count divided by sample size and bin width. The units are inverse units of the measurement. Total area is one when all observations are included.

```python run fig
fig,ax=plt.subplots(figsize=(8,3.6))
ax.hist(clean.total,bins=30,color="#0072B2",edgecolor="white")
ax.set(xlabel="Recorded count per day",ylabel="Days",title="Distribution of complete recorded days")
fig.tight_layout()
```

:::widget plot-bins Change the interval width
Move the slider to change the bin width, then switch between count and density while every simulated observation stays fixed.
:::

A narrow bin can make the graph noisy because each bin has fewer observations. A wide bin can hide separate concentrations of data. There is no single width that answers every question. Compare a few widths using the same origin and range, then explain the resolution you need. Never select a bin width only because it produces the desired shape.

:::predict If you double the width of equal-width histogram bins, must the maximum bar height decrease?
No. For a count histogram, combining adjacent bins can only increase or preserve their combined count. A density histogram divides by the width, so the interpretation of height changes.
:::

A box plot displays the median and quartiles. The median is the middle value: half of the observations lie below it. The lower quartile has a quarter of the observations below it, and the upper quartile has three quarters below it. The box extends from the lower quartile to the upper quartile. The interquartile range is their difference. With the conventional Matplotlib rule, whiskers extend to observed values within a specified multiple of that range beyond the quartiles. Values beyond the whiskers are plotted separately. These marks are not automatically faulty measurements. They are observations that are unusual under this particular descriptive rule.

```python run fig
clean["weekday"] = clean.date.dt.day_of_week
groups = [g.total.to_numpy() for _,g in clean.groupby("weekday")]
fig,ax=plt.subplots(figsize=(8,3.6))
ax.boxplot(groups,tick_labels=["Mon","Tue","Wed","Thu","Fri","Sat","Sun"])
ax.set(ylabel="Recorded count per day",title="Complete recorded days by weekday")
fig.tight_layout()
```

:::quiz
What does an observation outside the whiskers prove?
- [ ] The sensor failed. :: The rule concerns distance from quartiles and cannot identify a physical fault.
- [ ] The observation must be removed. :: Removal requires a separate data-quality justification.
- [x] It lies beyond the chosen whisker rule. :: The plot is a descriptive summary, which may highlight valid rare observations.
- [ ] It has a small p-value. :: A p-value is the result of a statistical test, which asks how often luck alone gives a result at least this extreme ([week 4](week4.html#permutation)). A box plot only describes the values. It tests nothing.
:::

:::exercise Inspect zeros
Find how many complete recorded days have zero total and consider their effect on the histogram.
---solution---
```python run
zero = clean.loc[clean.total.eq(0),["date","total"]]
print(zero.to_string(index=False))
```
These observations appear in the left tail of the distribution. Their consecutive dates suggest a common event. Inspect the hourly counts before assigning a cause. The distribution alone has lost temporal order, so it cannot tell whether the zeros are consecutive or scattered across the entire observation period.
:::

## Comparing categories {#categories}

You want to show that weekdays and weekends differ. The same two averages can look almost equal or very different, depending only on where the bars start. A reader who looks at your chart for five seconds takes away the picture, not the numbers.

A bar chart encodes magnitude using the length of a rectangle. The baseline matters because a reader compares lengths. Start a bar chart at zero when showing nonnegative magnitudes. If you need to highlight a small difference, a dot plot, which marks each value with a point instead of a bar, with an explicitly labelled restricted range often communicates that difference more directly. Report the actual magnitudes as well as the difference.

```python run fig
means = clean.groupby("weekday").total.mean()
fig,ax=plt.subplots(figsize=(8,3.6))
ax.bar(["Mon","Tue","Wed","Thu","Fri","Sat","Sun"],means,color="#0072B2")
ax.set(ylabel="Mean recorded count per day",ylim=(0,None))
fig.tight_layout()
print(means.round())
```

Averages can conceal variation, particularly when different groups have distinct shapes. A weekday total may be similar to a weekend total while its hourly pattern is completely different. Show profiles as well as totals. The average of the entire day mixes quiet hours and busy hours. A single number cannot show whether a peak happened during commuting time or in the middle of the day.

```python run fig
h = h.loc[h.timestamp.dt.normalize().isin(clean.date)].copy()
h["hour"] = h.timestamp.dt.hour
h["weekday"] = h.timestamp.dt.day_of_week
p = h.groupby(["weekday","hour"]).total.mean().unstack()
fig,axs=plt.subplots(1,2,sharey=True,figsize=(8,3.6))
for ax, days, title in zip(axs,[range(5),range(5,7)],["Weekdays","Weekend"]):
    for i in days:
        ax.plot(p.columns,p.loc[i],label=["Mon","Tue","Wed","Thu","Fri","Sat","Sun"][i])
    ax.set(xlabel="Local hour",title=title)
    ax.legend(fontsize=8)
axs[0].set_ylabel("Mean recorded count per hour")
fig.tight_layout()
```

These small multiples share the same y-axis scale so that equal heights mean equal counts across panels. If each panel chose its own maximum, curves with very different magnitudes could appear similar. Sometimes independent scales are useful for comparing shape alone. Label that decision clearly and avoid interpreting relative heights across panels.

```python run fig
fig,ax=plt.subplots(figsize=(8,3.6))
im=ax.imshow(p,aspect="auto",cmap="viridis",origin="upper")
ax.set(yticks=range(len(p)),yticklabels=["Mon","Tue","Wed","Thu","Fri","Sat","Sun"],
       xlabel="Local hour",title="Mean hourly recorded counts")
fig.colorbar(im,ax=ax,label="Count per hour")
fig.tight_layout()
```

The colour scale links the colour of each tile to its magnitude. A palette is the set of colours that a chart uses. Choose a sequential palette, which runs from light to dark, for ordered nonnegative quantities. Choose a diverging palette, in which two colours meet at a middle value, for differences that can be positive or negative, and put the middle at a meaningful reference such as zero. A missing cell should have a separate appearance. It must not look like a measured zero. A colour-blind safe palette and different line styles help readers distinguish categories even in grey-scale printing. Avoid relying on red and green alone.

:::quiz
Why share the vertical scale in small multiples?
- [ ] It makes the samples independent. :: Plot settings cannot alter the dependence of observations.
- [ ] It guarantees identical distributions. :: Different groups may have very different values and shapes.
- [ ] It removes the need for units. :: Shared axes still require a label explaining the measurement.
- [x] Equal heights represent equal values across panels. :: This permits direct comparisons of magnitude without rescaling.
:::

## The same data, different impression {#scales}

A chart can contain the correct numbers and still encourage the wrong comparison. Look at annual means for selected years. Both panels use exactly the same values. The left panel exaggerates the difference by starting bars close to their tops. The right panel starts from zero, allowing the lengths to express the magnitudes.

```python run fig
annual = clean.groupby(clean.date.dt.year).total.mean().loc[[2019,2025]]
fig,axs=plt.subplots(1,2,figsize=(8,3.6))
for ax in axs:
    ax.bar(annual.index.astype(str),annual,color="#0072B2")
    ax.set_ylabel("Mean recorded count per day")
axs[0].set(ylim=(annual.min()-100,annual.max()+100),title="Truncated baseline")
axs[1].set(ylim=(0,annual.max()+100),title="Zero baseline")
fig.tight_layout()
print(annual.round(1))
```

The apparent proportional difference between bar lengths changes even though the numbers are identical. A bar's length should represent its value. A line chart may legitimately zoom into a range to reveal variation, because the relevant feature can be the position or slope. Make limits visible and show context when the scale changes your interpretation. The aspect ratio, which is the width of a panel divided by its height, also changes the visual slope of a line. A tall, narrow panel makes a rise look steeper than a wide, short panel. Always describe changes in measured units relative to a time interval rather than judging steepness by eye.

:::widget plot-scale Change the baseline
Move the baseline on a simulated comparison and switch between bars and dots. Watch the visible length ratio while the underlying means stay fixed.
:::

A logarithmic axis represents equal ratios by equal distances. It is useful for positive measurements spanning a wide range. Zero and negative values have no finite logarithm on an ordinary log scale. Dropping zeros silently before plotting a log chart changes the population shown. Report the exclusions or retain a linear plot. Adding an arbitrary constant is a transformation with its own interpretation, not a simple fix.

```python run fig
fig,axs=plt.subplots(1,2,figsize=(8,3.6))
positive=clean.loc[clean.total.gt(0),"total"].sort_values().to_numpy()
for ax in axs:
    ax.plot(np.arange(len(positive)),positive)
    ax.set(xlabel="Rank among positive days",ylabel="Recorded count per day")
axs[0].set_title("Linear")
axs[1].set(title="Logarithmic",yscale="log")
fig.tight_layout()
```

A dual-axis plot has separate vertical scales for different quantities. For example, the same panel could show precipitation in millimetres and traffic in counts. By changing either scale independently, you can make the curves cross almost anywhere. A crossing has no physical interpretation because the two axes have different units. Prefer aligned panels with a shared time axis, or a scatter plot when your question concerns association.

:::quiz
Why can two curves with separate y-axes appear to track each other?
- [x] Independent limits can produce similar apparent heights. :: The alignment can be a product of the chosen scales rather than an association.
- [ ] Their units become identical automatically. :: Distinct axes retain their original units.
- [ ] The curves must have equal variances. :: Similar visual scales can conceal very different measured variances.
- [ ] A crossing establishes causation. :: A visual crossing has no causal interpretation and may be arbitrary.
:::

:::exercise Critique a comparison
A student uses monthly totals to argue that February is always less popular than March. What would you change?
---solution---
```python run
for label, frame in [("All recorded days", d), ("Complete recorded days", clean)]:
    full = frame[frame.date.dt.year.between(2013, 2025)]
    summary = full.groupby([full.date.dt.year, full.date.dt.month]).total.agg(["sum","mean","size"])
    feb = summary.xs(2, level=1)
    mar = summary.xs(3, level=1)
    print(label)
    print(pd.DataFrame({"Feb sum":feb["sum"],"Mar sum":mar["sum"],
                        "Feb mean":feb["mean"],"Mar mean":mar["mean"]}).round(1))
```
The universal claim is false: in 2020, February had a recorded total of 72,457 compared with 57,897 in March. The reversal also holds under the complete-recorded-day rule used for the figures. The table explicitly compares both populations. The sum depends on the number of recorded calendar days. Compare daily means to control for the different duration, and show the spread of daily counts. Even then, a difference between months does not establish a causal effect of the calendar month because weather and other influences can differ.
:::

## Labels, captions and reproducibility {#ship}

Three months later someone asks which days were left out of your figure, and you cannot say. A figure without its caption and its script is a picture, not evidence.

A reader needs to know what quantity is shown, in which unit, over which observations. A caption should explain selection, aggregation and meaningful exclusions. For the hourly profile, say that each line reports the average recorded count within an hour and day-of-week group across complete recorded days in the snapshot. The title of the source now includes bicycles and scooters, so use the term recorded count unless the measurement definition is known in more detail.

A reproducible figure starts with a script that loads the project snapshot, computes the summary and saves the figure. Set a fixed figure size and choose a filename relative to the project root. A vector format such as SVG or PDF stores the lines and letters themselves, so the figure stays sharp at any size. A raster format such as PNG stores a grid of coloured dots. Save a vector format for diagrams and line charts when possible, and a raster format when needed for photographs or dense scatter plots. The exact rendered font can depend on the installed environment. Keep the code and input so the figure can be rebuilt and inspected.

```python run
from pathlib import Path
fig,ax=plt.subplots(figsize=(8,3.6))
ax.plot(monthly.index,monthly,color="#0072B2")
ax.set(xlabel="Month",ylabel="Mean recorded count per day")
fig.tight_layout()
Path("figs").mkdir(exist_ok=True)
fig.savefig("figs/monthly_profile.png",dpi=150)
print(Path("figs/monthly_profile.png").exists())
```

:::quiz
What belongs in a caption for the monthly line?
- [ ] Only the name of the plotting library. :: The library does not explain what the values represent.
- [x] The aggregation, units, date coverage and missing-value rule. :: These let a reader reconstruct the meaning of each plotted point.
- [ ] A statement that the picture proves a cause. :: Time patterns alone cannot identify cause.
- [ ] Every line of the script. :: The script should be available separately so the caption can explain the substantive choices.
:::

:::exercise Restore an honest scale
A partner supplies a bar chart with a lower limit equal to the smallest bar. Explain the problem and construct a corrected figure.
---solution---
```python run fig
fig,ax=plt.subplots(figsize=(8,3.6))
ax.bar(annual.index.astype(str),annual)
ax.set(ylim=(0,None),ylabel="Mean recorded count per day")
fig.tight_layout()
```
The smallest bar was previously invisible, despite representing a positive measurement. Restoring the zero baseline lets the relative lengths reflect the ratio of the two means. If the task is to estimate their difference precisely, also report the difference in counts per day and the corresponding dates.
:::

:::quiz
What does a density histogram with unequal bin widths encode?
- [ ] The height is the number of observations. :: Density divides the count by the sample size and interval width.
- [ ] Every bar has equal probability. :: Different intervals can contain different fractions of the observations.
- [x] The area of each bar is its relative frequency. :: Multiplying density by the interval width yields the fraction of observations in that interval.
- [ ] The horizontal axis becomes a probability. :: The horizontal axis still represents the original measurement units.
:::

:::quiz
A log plot omits all days with zero traffic. What should the caption say?
- [ ] Nothing, since zeros contain no information. :: A recorded zero can be evidence of a failure or a real event.
- [ ] The plot includes the whole snapshot. :: Excluded observations make that description inaccurate.
- [ ] The zeros were converted to missing values by the sensor. :: The visual transformation cannot establish what the sensor did.
- [x] The plot includes positive recorded days only. :: A logarithmic axis requires positive values, and the selection must be disclosed.
:::

## Reference and checklist {#reference ref}

A figure is the part of your work that other people copy into their slides. A mistake in it travels further than a mistake in a table, and without your explanation beside it. Go through this list before you give a figure to anyone.

Before shipping a chart, ask a partner to identify the observation unit, aggregation and units without your help. Then have them reproduce the chart from the project root. A discrepancy can reveal a hidden preprocessing step. Compare the displayed values with an independent calculation on a small subset.

- Choose a chart that answers the stated question.
- Check counts of excluded and missing records.
- Check limits, scales and aspect ratio.
- Check that categories have distinguishable marks or colours.
- Label quantities and units.
- Give a caption describing aggregation and coverage.
- Save the code and figure with reproducible paths.

:::cards
- Figure :: Whole drawing containing plotting areas.
- Axes :: Individual plotting area and coordinate system.
- Line plot :: Shows an ordered sequence of observations.
- Scatter plot :: Represents paired measurements as points.
- Histogram :: Counts or densities within intervals.
- Bin width :: Width of an interval in a histogram.
- Density :: Relative frequency per unit of horizontal distance.
- Box plot :: Summary of quartiles, median and whiskers.
- Bar chart :: Magnitudes represented by rectangular lengths.
- Small multiples :: Repeated comparable panels for distinct groups.
- Heatmap :: Table of magnitudes encoded as colours.
- Logarithmic scale :: Equal ratios occupy equal visual distances.
- Overplotting :: Multiple marks cover one another.
- Caption :: Explanation of the plotted quantity and calculation.
:::
