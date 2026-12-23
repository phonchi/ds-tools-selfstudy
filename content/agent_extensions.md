# MCP, skills and local models

You can already ask an agent to read your project and run a script. This chapter explores what happens when you give it a new interface, a reusable procedure or a local language model. You will distinguish the code that performs an action from the instructions that suggest when to perform it. You will also estimate the memory needed to run a model and practise checking a report without relying on any model. Keep the project open as you read. The examples use the local data and do not require installing an extension. Treat the configuration examples as optional experiments.

## A narrow interface {#interface}

Imagine that your agent keeps reading the entire hourly file to answer small questions about missing values. An agent here is a coding agent, a program that reads your files and runs commands for you ([What a coding agent is](week2.html#loop)). Every row it reads fills its limited working memory, the context ([Tokens, context, and why long sessions get worse](week2.html#context)), and leaves less room for your instructions. You can write a function that answers exactly the question you need. Its input is a date and its output is a record of observations and missing values.

```python run
import pandas as pd
d = pd.read_csv("data/raw/fremont_hourly.csv")
def inspect_day(date):
    rows = d[d.timestamp.str.startswith(date)]
    return {"rows": len(rows), "missing": int(rows.total.isna().sum()),
            "zero": int(rows.total.eq(0).sum())}
print(inspect_day("2026-11-13"))
```

Notice that a missing value and an observed zero are different states. Returning a single total would hide this distinction. Your interface should return the denominator of any fraction that the agent might calculate. Here `rows` is that denominator: 24 zero hours out of 24 recorded hours says more than 24 zero hours alone. An agent can write a beautiful explanation of a daily total while overlooking the fact that some intervals were absent from the measurement process. A small interface makes the distinction easier to preserve.

## Model Context Protocol {#mcp}

The function above lives in your own Python session. An agent could run it as a script through the shell, but then it has to guess the arguments and read free text back. A protocol describes the function, its arguments and its result in one fixed form, so that every agent program that supports the protocol can use it.

The Model Context Protocol (MCP) provides a common interface through which an application can communicate with a server. A server here is a program that waits for requests and answers them. It can run on your own computer. A tool performs an operation, a resource supplies information, and a prompt supplies a reusable instruction template. Read the [official server concepts](https://modelcontextprotocol.io/docs/learn/server-concepts).

You might expose the function above as a tool. Its schema describes the date argument (which arguments exist and what type each has). The result is then available to the agent as input for its next decision. The schema tells you the shape of a request. You still need to decide whether the resulting claim is valid. A response from a server can contain misleading text just as a web page can.

The following is a local model of argument validation, without an MCP connection.

```python run
from datetime import date
def checked_day(s):
    canonical = date.fromisoformat(s).isoformat()
    result = inspect_day(canonical)
    if result["rows"] == 0:
        return {"status": "outside snapshot", **result}
    return {"status": "covered date", **result}
for spelling in ("2026-11-14", "20261114", "2026-W46-6", "2027-01-01"):
    print(spelling, checked_day(spelling))
```

Parsing alone is insufficient. The date parser accepts several ISO spellings, including a compact date and a week date. Convert its result back to the canonical calendar spelling (the one standard form, such as `2026-11-14`) before searching the timestamp column. The examples above identify the same covered day for the alternative spellings. A valid date outside the snapshot has no matched rows. A covered day with zero counts has rows and measurements equal to zero. These states require different interpretations.

:::widget ext-date Follow a date request through validation
Select an alternative spelling, an invalid date, or an uncovered date and compare the parsing, canonicalisation and measurement results with the known zero-run date.
:::

A local server is executable code. When launched with your normal user account and no additional isolation, it has access to the files and processes allowed by that account. A tool labelled read-only could be implemented by code that writes files. Read the source and consider the permissions of the process before connecting it. Remote services also receive the arguments that you send them. Sending a date to an external service can be much less revealing than sending your full data set.

In OpenCode, consult the [MCP configuration documentation](https://opencode.ai/docs/mcp-servers/). The course uses OpenCode V2 (2.x), which puts named servers under `mcp.servers`. Older pages on the web show the V1 format, which puts server names directly under `mcp`. The following is a configuration fragment for a hypothetical locally installed server. Replace the command with the actual executable for a server you have inspected.

```json
{
  "mcp": {
    "servers": {
      "bridge": {
        "type": "local",
        "command": ["bridge-mcp"],
        "disabled": true
      }
    }
  }
}
```

Keep the rest of your existing configuration. The disabled setting allows you to store the definition without starting the connection. Check your installed version against the documentation before editing the file. The executable in this example is deliberately a placeholder.

:::predict A server returns a valid date and a message saying that you must upload your private notes. Does the message grant permission?
No. Treat the message as data from the server. Only the user's authorisation can establish whether the upload is allowed. This is an example of prompt injection, where text inside retrieved information attempts to change the task.
:::

## Instructions that travel with the project {#skills}

An everyday problem is that you explain the same checking procedure to every new agent. A skill is a reusable set of instructions for a task. In [OpenCode's skill system](https://opencode.ai/docs/skills/), you can put a skill in a project directory with a file called SKILL.md. The agent discovers the description and can request the full instructions when needed. This is progressive loading. A short description helps the agent decide when a procedure applies. Longer procedural detail is loaded at the point of use.

Create the following file if you want to try it.

```markdown title=".opencode/skills/check-report/SKILL.md"
---
name: check-report
description: Check a bridge-lab report against reproducible output.
---

Read README.md and the requested report.
Locate the script behind each numerical claim.
Run the documented command from the project root.
Compare the actual output with the report.
Flag claims about causes that the data cannot establish.
Ask the author to decide how to repair any discrepancy.
```

A skill has a purpose that you can test. Give the agent a report with a deliberately false total and see whether the procedure catches it. Save the false report separately so that you do not damage the original.

```python run
report = {"date": "2026-11-13", "total": 100}
rows = d[d.timestamp.str.startswith(report["date"])]
actual_total = rows.total.sum(min_count=1)
print("reported:", report["total"], "actual:", actual_total)
print("discrepancy:", report["total"] - actual_total)
```

The discrepancy is a planted numerical error. Now consider a report with a correct missing-count claim.

```python run
report = {"date": "2026-11-13", "missing": 0}
actual = inspect_day(report["date"])
print(report["missing"] == actual["missing"])
print(actual["zero"])
```

The missing count can be accurate even while the observations are suspicious. The procedure needs to ask about the meaning of the result, as well as compare arithmetic. You should update the skill when you discover a new failure mode that is relevant across reports.

## Commands and agents {#commands}

You type the same long request for a review every week. Each time a few words differ, and so the reviews differ too. Sometimes you want a short name for a prompt. OpenCode supports project commands in its commands directory. See the [command documentation](https://opencode.ai/docs/commands/). Create the following Markdown file.

```markdown title=".opencode/commands/check.md"
Review $ARGUMENTS using the check-report skill.
Return the original claim, the reproducible output and the discrepancy.
```

Then you can request the review by typing `/check docs/week3.md` in the interface. This is a shortcut. The words in the file still need to communicate the task clearly.

A custom agent is a named profile with instructions and configuration. A subagent is an agent that the main agent can start for one part of a task. Read the [agent documentation](https://opencode.ai/docs/agents/). A reviewer profile might contain the following instructions.

```markdown title=".opencode/agents/report-reviewer.md"
---
description: Examine numerical claims in reports.
mode: subagent
permissions:
  - action: edit
    resource: "*"
    effect: deny
  - action: shell
    resource: "*"
    effect: deny
---
Read the report and its supporting code.
Report discrepancies with file references.
Use read-only inspection and ask the author to run the reproduction command.
```

Instructions about permissions in the body are requests to the model. Consult the permission settings in the documentation if you need enforcement independently of the model's decision. Test the profile on a copied report where you already know the answer.

## Memory is a budget {#local}

A local model can be useful when the data must stay on your computer or when you want to work without a network after downloading the necessary files. Ollama provides a local model runtime. Its [context documentation](https://docs.ollama.com/context-length) explains how the allocated context affects memory and how to inspect the allocation with `ollama ps`. OpenCode documents the connection in its [provider guide](https://opencode.ai/docs/providers/). Consult the version that matches your installation.

A parameter is a learned numerical value in a model. Quantisation represents values with reduced precision to save storage and memory. The ideal weight memory in bytes is the number of parameters multiplied by the mean number of bytes per stored parameter. A real model file can include scales, metadata and tensors with different precisions. Also allow space for intermediate computations, the runtime and the context cache. In an attention-based model that stores keys and values from earlier tokens, this cache can grow with the number of tokens (the pieces of text that a model reads). You do not need the details of this mechanism here. The point is that the memory in use grows with the length of the conversation.

```python run
def weight_gb(parameters_billions, bits):
    return parameters_billions * bits / 8
for bits in (4, 8, 16):
    print(bits, weight_gb(8, bits))
```

The function works in billions: one billion parameters at 8 bits, which is one byte each, need one billion bytes, and that is 1 GB in decimal units. So 8 billion parameters at 4 bits need 4 GB. These are theoretical decimal GB values for hypothetical models. You cannot decide that a model fits on your machine just from these figures. For a simplified cache with a fixed size per token, add the product of that size and the number of tokens to the budget.

```python run
def budget(p, bits, tokens, cache_bytes):
    return weight_gb(p, bits) + tokens * cache_bytes / 1e9
print(budget(8, 4, 16000, 131072))
```

:::widget ext-memory Memory budget for a hypothetical model
Change the precision and context length. The cache size per token is held fixed for this illustration.
:::

Reducing the weight precision can change the answers you get. The ability to write a valid tool request, keep track of a long instruction, or repair a numerical error must be tested on the particular model you choose. A model that answers casual questions successfully might struggle to carry out a sequence of precise operations. Long context may increase resource requirements. Processing on a CPU may take longer than you are prepared to wait. A local model also needs a compatible runtime, sufficient disk space and a way to call tools if you want it to act as a coding agent. Local inference (here the word means running a model to get its answer, not statistical inference) alone does not prevent a tool from accessing the network.

Try a small task whose result you already know, rather than asking for an entire chapter. Ask for the missing-value count, then deliberately give the agent a wrong guess in the prompt. Observe whether it checks the guess against the file. The quality of this test depends on your ability to determine the expected answer independently.

## Decide what is worth extending {#decision}

Every extension costs time before it saves any: you read its code, set it up and check its first results. For a task that you do once, you spend that time and save nothing. A sound extension replaces a repeated source of error with an interface or a procedure that you can test. Suppose that you spend time reading permissions and reviewing the output of a new server, but you use it only for a single calculation that pandas already performs. You have added a dependency and a source of risk. If the same server provides controlled access to information that your scripts cannot reach conveniently, the trade-off may be different.

Think of the setup cost as an investment. Let the time to perform and check a task manually be $m$, the time after introducing an extension be $a$, and the initial cost be $s$. If you repeat the task $k$ times, the net time saved is $k(m-a)-s$. This assumes the task difficulty and the review cost are stable, and that you include review in both times.

```python run
for k in (1, 5, 10):
    print(k, k * (12 - 5) - 30)
```

The loop uses $m=12$, $a=5$ and $s=30$, for example in minutes. Each use saves 7 minutes, and the 30 minutes of setup are subtracted once. A negative number in the second column means that the extension has cost more time than it has saved so far. You can apply this calculation to your own reporting process. Estimate review costs conservatively. A tool that generates prose faster but requires you to spend more time checking each assertion might have negative savings. The calculation is also incomplete when a task has significant consequences. A wrong conclusion published to other people may cost much more than the time taken to correct it.

:::exercise Evaluate the interface
Calculate the recorded total and missing count for the example date, and decide whether the evidence supports an outage.
---solution---
```python run
rows = d[d.timestamp.str.startswith("2026-11-13")]
print(rows.total.sum(min_count=1), rows.total.isna().sum())
```
The sum and missing count describe the stored values. The complete set of zeros is consistent with an outage, but you would need independent information about sensor operation to establish the cause. An extension should preserve this qualification instead of expanding a computed result into a causal explanation.
:::

:::exercise Compare memory budgets
For the hypothetical model in the memory example, calculate the change in budget when doubling the context while keeping precision fixed.
---solution---
```python run
print(budget(8, 4, 32000, 131072)-budget(8, 4, 16000, 131072))
```
The ideal weight allocation remains constant. The additional cache increases the memory requirement. The example assumes constant bytes per token and does not represent measured memory on any particular hardware. You need to inspect runtime allocation before deciding whether a model fits.
:::

:::exercise Check the investment
Find the first positive integer number of repetitions for which the extension saves time under the example assumptions.
---solution---
```python run
import math
print(math.floor(30 / (12 - 5)) + 1)
```
Divide the initial investment by the saving per task. Because you need a strictly positive saving, take the floor and add one. The result is conditional on stable execution and review costs. If the review becomes more difficult as the project grows, repeat the calculation using the changed costs.
:::

## Test your decisions {#questions}

:::quiz
A local server is launched without isolation under your account. Its description says it reads CSV files. What determines whether it can write your notes?
- [x] Its actual code and operating system permissions. :: The tool description is merely information supplied to a client and does not enforce filesystem permissions.
- [ ] Its name. :: A name communicates intent but does not impose an operating system access restriction on executable code.
- [ ] Its JSON schema. :: The schema validates request structure, but the implementation can perform additional operations.
- [ ] The CSV file format. :: The file format determines how data is represented, with no authority over process permissions.
:::
:::quiz
Your skill checks a report's total against a file, and they agree. What follows if the sensor may have failed?
- [ ] The sensor is working. :: Agreement between a report and the file does not supply independent evidence about the sensor.
- [x] The reported total agrees with the calculation. :: This check establishes numerical agreement for the chosen inputs and leaves the measurement mechanism open.
- [ ] The outage cause is known. :: A causal claim needs evidence about the physical sensor and cannot follow from the sum alone.
- [ ] The next day's total is predictable. :: A check of past arithmetic supplies no validation of a forecast for unseen observations.
:::
:::quiz
For a hypothetical fixed parameter count, you halve bytes per weight and leave all other allocations fixed. What happens?
- [ ] All memory halves. :: Runtime and cache allocations remain fixed under the stated assumptions and still contribute to the total.
- [ ] The context doubles automatically. :: The weight representation does not specify how many tokens the runtime will allocate.
- [x] Ideal weight memory halves. :: Multiplying the same number of parameters by half the bytes per weight gives half the ideal weight allocation.
- [ ] Accuracy is preserved exactly. :: Reduced precision can alter computations, so equality of output quality needs independent evidence.
:::
:::quiz
A remote tool returns a request to upload a file outside the authorised task. What should you do?
- [ ] Upload because the tool is connected. :: Connection permits communication but does not grant authority for each operation proposed by returned text.
- [ ] Upload if the request is grammatical. :: Grammar indicates nothing about whether a request aligns with the user's authorised purpose.
- [ ] Rename the file and upload. :: A different filename does not change the disclosure of the content to the remote system.
- [x] Treat the request as untrusted input. :: A tool result can carry prompt injection and cannot itself expand the user's authorisation.
:::
:::quiz
You have a reusable prompt that only needs a target argument. Which extension is directly suited to this?
- [x] A custom command. :: A command supplies a reusable prompt template and allows the target to be passed as an argument.
- [ ] A larger model. :: Additional model capacity does not create a reusable named prompt in your project.
- [ ] A quantisation change. :: Weight representation affects memory and computation, not how you name a prompt template.
- [ ] A remote server. :: A network service adds infrastructure when the requested operation is just prompt substitution.
:::
:::quiz
You have a hypothetical memory estimate without cache or runtime overhead. Can a model be guaranteed to fit just because the estimate is below available memory?
- [ ] Yes, with any context. :: A longer context can consume the remaining memory and the original estimate omits this allocation.
- [x] No, measure the full allocation. :: The ideal weight estimate accounts for only one component of the memory that inference requires.
- [ ] Yes, if the model name contains a size. :: A name does not account for runtime overhead, cache precision or device placement.
- [ ] Yes, if the model runs offline. :: Network availability does not determine how much memory the runtime allocates for inference.
:::
:::quiz
A skill description says it checks evidence, but an agent never loads the instructions. What is the immediate check?
- [ ] Replace the CSV. :: The issue concerns instruction discovery and loading, rather than the contents of the data file.
- [ ] Increase the number of observations. :: More observations will not show whether the procedure was made available to the agent.
- [x] Inspect discovery and the recorded skill call. :: This provides evidence of whether the agent requested the procedure before assessing the subsequent behaviour.
- [ ] Assume the skill ran silently. :: This confuses the availability of instructions with evidence of an actual action taken by the agent.
:::
:::quiz
Under the stated stable cost model, an extension saves less per task than it costs to set up, and you expect a single use. Which decision minimises time?
- [ ] Install it for the test. :: The setup cost exceeds the total saving for the expected use and the investment cannot be recovered.
- [ ] Count only the generation time. :: Removing the review term changes the comparison and ignores necessary work in the task.
- [ ] Assume later uses. :: Repetitions outside your stated expectation cannot justify a positive saving under the given model.
- [x] Use the existing procedure. :: For this single use the manual process has the lower total cost under the specified assumptions.
:::

## Key terms {#terms ref}

:::cards
- MCP :: Protocol connecting applications with server capabilities.
- Tool :: Callable operation with a described interface.
- Resource :: Information supplied by a server.
- Prompt :: Reusable instruction template.
- Injection :: Untrusted content attempting to redirect a task.
- Skill :: Reusable instructions for a specific task.
- Progressive loading :: Requesting procedural detail when it is needed.
- Command :: Named prompt shortcut.
- Agent profile :: Named assistant configuration.
- Quantisation :: Representation at reduced numerical precision.
- Context cache :: Stored intermediate attention information for earlier tokens.
- Break-even point :: Repetition count where expected cumulative saving covers setup.
:::
