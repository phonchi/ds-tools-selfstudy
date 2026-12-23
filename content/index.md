# Claim, Check, Ship

:::html
<div class="exhibits">
<p class="ex-q">One question for every result: <b>how would I know if it were wrong?</b></p>
<a href="week5.html"><small>Looks right</small><b>98%</b><span>accurate in cross-validation</span><small class="bad">Check</small><b class="bad">51%</b><span>on new people: the data were pure noise</span></a>
<a href="week3.html"><small>Looks right</small><b>415,570 mm</b><span>of rain in the joined table</span><small class="bad">Check</small><b class="bad">&times; 24</b><span>the join counted every day once per hour</span></a>
<a href="week2.html"><small>Looks right</small><b>4 passed</b><span>every test of the analysis is green</span><small class="bad">Check</small><b class="bad">git diff</b><span>the agent had edited the tests</span></a>
<p class="ex-d">Each week starts with a result like these and gives you the tools to catch it. The examples use one real data set: every hour of bicycle traffic on Seattle's Fremont Bridge from 2012 to 2026, with daily weather.</p>
</div>
:::

## The course, week by week {#weeks}

:::html
<div class="weekmap">
<div class="wk" style="{{tint:week1}}"><a class="wk-t" href="week1.html" tabindex="-1" aria-hidden="true">{{thumb:week1}}</a><div><small>Week 1</small><h4>Can a stranger rerun my work?</h4><p>Shell, Git, uv. Rebuild your own figure from a clean copy, as a stranger would.</p></div><div class="wk-l"><a class="main" href="week1.html">Chapter 1</a><a href="lab1.html">Lab 1</a></div></div>
<div class="wk" style="{{tint:week2}}"><a class="wk-t" href="week2.html" tabindex="-1" aria-hidden="true">{{thumb:week2}}</a><div><small>Week 2</small><h4>What can I delegate, and how do I catch mistakes?</h4><p>Coding agents, precise briefs, permissions. Find five planted errors in a patch.</p></div><div class="wk-l"><a class="main" href="week2.html">Chapter 2</a><a href="lab2.html">Lab 2</a></div></div>
<div class="wk" style="{{tint:week3}}"><a class="wk-t" href="week3.html" tabindex="-1" aria-hidden="true">{{thumb:week3}}</a><div><small>Week 3</small><h4>Is the data what I think it is?</h4><p>DuckDB, pandas, Pandera. Catch the join that multiplies the rain, then find planted defects.</p></div><div class="wk-l"><a class="main" href="week3.html">Chapter 3</a><a href="lab3.html">Lab 3</a></div></div>
<div class="wk" style="{{tint:week4}}"><a class="wk-t" href="week4.html" tabindex="-1" aria-hidden="true">{{thumb:week4}}</a><div><small>Week 4</small><h4>Would this happen by chance?</h4><p>Simulation, bootstrap, permutation. Build a wall of intervals and count the ones that miss.</p></div><div class="wk-l"><a class="main" href="week4.html">Chapter 4</a><a href="lab4.html">Lab 4</a></div></div>
<div class="wk" style="{{tint:week5}}"><a class="wk-t" href="week5.html" tabindex="-1" aria-hidden="true">{{thumb:week5}}</a><div><small>Week 5</small><h4>Is my model good, or did I fool myself?</h4><p>Validation, leakage, pipelines, explanation. Take apart a brilliant model that knows nothing.</p></div><div class="wk-l"><a class="main" href="week5.html">Chapter 5</a><a href="lab5.html">Lab 5</a></div></div>
<div class="wk" style="{{tint:week6}}"><a class="wk-t" href="week6.html" tabindex="-1" aria-hidden="true">{{thumb:week6}}</a><div><small>Week 6</small><h4>What does certainty cost?</h4><p>Hypothesis, Z3, Lean 4. Break confident claims, then prove one that survives.</p></div><div class="wk-l"><a class="main" href="week6.html">Chapter 6</a><a href="lab6.html">Lab 6</a></div></div>
<div class="wk" style="{{tint:week7}}"><a class="wk-t" href="week7.html" tabindex="-1" aria-hidden="true">{{thumb:week7}}</a><div><small>Week 7</small><h4>When did the world change?</h4><p>Optional reading. Tell a real change from a broken sensor.</p></div><div class="wk-l"><a class="main" href="week7.html">Chapter 7</a></div></div>
</div>
:::

## How to use a chapter {#how}

:::html
<div class="loop">
<div><b>1 After the lecture</b>Nothing has to be read before class. Sections marked <em>Monday</em> and <em>Wednesday</em> follow the lectures. The top of each chapter names what to reread in thirty minutes.</div>
<div><b>2 Predict</b>When a box says <em>Predict first</em>, write your answer down before you open it. Being wrong at that moment is how the idea stays with you.</div>
<div><b>3 Run it</b>The outputs on these pages come from running the code shown. Copy it, change one thing and see what happens.</div>
<div><b>4 Go further</b>Sections marked <em>Optional</em>, the exercises and the labs are extra practice. Nothing here is handed in.</div>
</div>
:::

If you have never used a terminal, Bash or Git, begin with [First steps](first_steps.html). Then [set up your computer](setup.html). If your Python needs practice, work through the [Python refresher](python.html), [NumPy and pandas](numpy_pandas.html), and [plots that tell the truth](plotting.html). If you have never taken a statistics course, [Chance from zero](chance.html) prepares you for week 4.

## Theory and reading {#theory}

These pages contain definitions, theorems with proofs, and simulations that let you see each theorem at work. All of them are optional for now. The lecture topics in Seattle are not confirmed, so which pages to read before the visit is **to be determined**.

:::html
<div class="cks">
<div class="ck"><div class="ck-d"><small>Optional</small>basics</div><div class="ck-p"><a href="inference.html" style="{{tint:inference}}"><b>Probability and inference</b>Estimators, intervals, tests, likelihood</a><a href="risk.html" style="{{tint:risk}}"><b>Risk, regularisation and selection</b>Loss, bias and variance, ridge, lasso, PCA</a></div></div>
<div class="ck"><div class="ck-d"><small>Optional</small>further</div><div class="ck-p"><a href="density_clustering.html" style="{{tint:density_clustering}}"><b>Density estimation and clustering</b>Kernels, bandwidth, mixtures, k-means</a><a href="highdim.html" style="{{tint:highdim}}"><b>High-dimensional probability</b>Concentration, geometry, random projection</a><a href="xai.html" style="{{tint:xai}}"><b>Explaining models</b>Importance, partial dependence, Shapley values</a><a href="neural.html" style="{{tint:neural}}"><b>Neural networks in one sitting</b>Backpropagation from NumPy</a><a href="statistical_english.html" style="{{tint:statistical_english}}"><b>Reading and asking in statistical English</b>Follow a lecture, ask a good question</a></div></div>
</div>
:::

## Optional toolbox {#toolbox}

Nobody needs all of these. Open one when your project asks for it.

:::html
<div class="shelf">
<a href="finding_data.html" style="{{tint:finding_data}}"><b>Colab, Kaggle and finding data</b><span>Free computing, data sources, licences</span><small>45 min</small></a>
<a href="cleaning.html" style="{{tint:cleaning}}"><b>Cleaning and feature recipes</b><span>Missing values, outliers, encodings, time features</span><small>60 min</small></a>
<a href="tuning.html" style="{{tint:tuning}}"><b>Tuning and experiment tracking</b><span>Search, nested validation, a log you can still read in July</span><small>60 min</small></a>
<a href="serving.html" style="{{tint:serving}}"><b>Serving a model</b><span>From a script to a tested API</span><small>45 min</small></a>
<a href="agent_extensions.html" style="{{tint:agent_extensions}}"><b>MCP, skills and local models</b><span>Give an agent new tools, or run one yourself</span><small>60 min</small></a>
<a href="multi_agent.html" style="{{tint:multi_agent}}"><b>Several agents at once</b><span>Worktrees, Herdr, T3 Code, Orca</span><small>45 min</small></a>
<a href="verification.html" style="{{tint:verification}}"><b>The verification landscape</b><span>What Lean, Verus, PDD Kit, Bend 2 and Rattle check</span><small>75 min</small></a>
<a href="cheatsheet.html" style="{{tint:cheatsheet}}"><b>Cheatsheet</b><span>Commands, patterns and checks from all seven weeks</span><small>look it up</small></a>
</div>
:::
