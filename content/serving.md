# Serving a model

A prediction in a notebook is only the beginning of a service. You need to decide who will use it, what information they can supply, and what happens when their request is wrong. You will build an application programming interface (API) for a bridge count predictor and test it without starting a network server. You will also explore batch predictions, artefact identity, request validation and monitoring. Work from your course project and keep the example local. The goal is to make the prediction reproducible and the interface dependable enough that another person could use it without knowing the model's implementation.

From the project root, prepare the optional dependencies once.

```bash
uv sync --locked --group toolbox
```

Use `uv run --group toolbox python` for the Python session on this page.

## Decide how the model will be used {#modes}

Your model of the bridge works in your notebook. Now a planner at the city wants its forecast every morning, and the planner has no Python and will not open your notebook. How do the numbers reach that person? This page is optional reading for anyone who wants to see what happens to a model after it is fitted.

A script is often sufficient if you are the only person who needs a prediction. You run it with explicit arguments and observe its output. A batch job produces predictions for a collection of records, perhaps for a daily report. It can sort records, check the input file, and write the results together. An API accepts individual requests from another program and returns responses. This is useful when the caller does not have access to the model's Python environment.

Choose the interface according to the decision. If a planner only needs a report tomorrow morning, a daily batch may suffice. A web application that uses the forecast when a user changes the date might benefit from an API. A server adds responsibilities such as handling concurrent requests, failures and service availability. You cannot infer its necessary throughput (how many requests it must answer per second) from the model's validation accuracy.

The following model predicts the recorded count from hour of day and the count observed at the same hour on the previous day. Use a historical training period so that the model's inputs are precise. The lag must already be measured when the forecast is requested. In the code, `Ridge` is a linear model: its prediction is a weighted sum of the inputs, fitted with a small penalty on large weights ([What is a model?](week5.html#model)). `shift(24)` takes the count from 24 rows, here 24 hours, earlier. The hour is turned into a sine and a cosine, the two coordinates of a point on a circle, so that 23:00 lies next to 00:00 as it does on a clock face.

```python run
import numpy as np
import pandas as pd
from src.bridge import load_hourly
from sklearn.linear_model import Ridge
d = load_hourly()
d = d[d.timestamp.dt.year.eq(2019)].copy()
assert d.timestamp.diff().dropna().eq(pd.Timedelta(hours=1)).all()
d["lag"] = d.total.shift(24)
d["hour"] = d.timestamp.dt.hour
d = d.dropna()
def features(hour,lag):
    phase = np.asarray(hour)*2*np.pi/24
    return np.column_stack([np.sin(phase),np.cos(phase),lag])
model = Ridge(alpha=1).fit(features(d.hour,d.lag),d.total)
def forecast(hour,lag):
    return np.maximum(0,model.predict(features(hour,lag)))
print(forecast([8,17],[200,200]).round(2))
```

The clipping ensures that the predicted count cannot be negative. It is a modelling decision and should also be included during validation. A predicted count need not be an integer because an estimate of conditional mean count (the mean count over all hours that have these inputs, see [Conditioning on information](inference.html#conditional)) can be fractional. The consumer needs to know the units and the horizon (how far ahead the forecast looks). The model does not take tomorrow's observed weather or measurements from the future.

For a batch job you can compute features for many rows at once. The result must remain linked to input identity. Avoid sorting predictions independently of the rows to which they belong.

```python run
batch = d.tail().copy()
batch["prediction"] = forecast(batch.hour,batch.lag)
print(batch[["timestamp","lag","prediction"]].round(2))
```

An application might place these results in a file. Write the output to a temporary file, check its schema (its columns and their types) and then replace the previous complete output on the same filesystem. A consumer should never read a report that is only partly written.

The forecast origin (the moment at which a forecast is made) is immediately before the target hour begins, for a succession of hourly predictions. For example, before the hour beginning at 08:00 on 2019-01-02, use the completed count labelled 08:00 on 2019-01-01. Assume it has arrived by the forecast origin. Within each evaluation period, coefficients remain fixed while lag inputs are refreshed as observations arrive. This is not a batch of forecasts issued at the start of the evaluation period. The timestamp assertion checks the hourly label grid before using a row shift; local daylight-saving labels still require interpretation.

## Validate the boundary {#boundary}

The caller may send a text string instead of a number or supply a count with the wrong units. A type annotation by itself does not enforce the scientific meaning of a request. Define a schema with a type, the allowed range and any required fields. Use strict validation when you want the caller to correct a malformed value instead of quietly coercing it, that is, converting it, for example the text `"8"` into the number 8.

FastAPI provides the web interface and Pydantic provides the schema. The following application accepts a JSON request and returns a prediction together with a model identifier. JSON is a text format for data that looks like a Python dictionary, for example `{"hour": 8, "lag": 200}`. The identifier here describes the teaching artefact; a real service should attach a persistent identifier derived from its model and preprocessing files.

```python run hide
import asyncio
from fastapi.testclient import TestClient as _TestClient
class _LocalLoop(asyncio.SelectorEventLoop):
    def run_forever(self):
        def tick():
            if not self.is_closed():
                self.call_later(.01, tick)
        self.call_soon(tick)
        super().run_forever()
_original_init = _TestClient.__init__
def _local_init(self, *args, **kwargs):
    kwargs.setdefault("backend_options", {"loop_factory": _LocalLoop})
    _original_init(self, *args, **kwargs)
_TestClient.__init__ = _local_init
```

```python run
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, ConfigDict
from fastapi.testclient import TestClient

class Request(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    hour: int = Field(ge=0,le=23)
    lag: int = Field(ge=0)

app = FastAPI()
MODEL_ID = "bridge-ridge-historical"
@app.get("/health")
async def health():
    if model is None:
        raise HTTPException(503, "Model unavailable")
    probe = forecast([8],[200])[0]
    if not np.isfinite(probe):
        raise HTTPException(503, "Invalid model prediction")
    return {"ready":True,"model":MODEL_ID}

@app.post("/predict")
async def predict(request: Request):
    if model is None:
        raise HTTPException(503, "Model unavailable")
    value = forecast([request.hour],[request.lag])[0]
    return {"prediction":float(value),"model":MODEL_ID}

client = TestClient(app)
response = client.post("/predict",json={"hour":8,"lag":200})
print(response.status_code,response.json())
```

The printed 200 is the HTTP status code, the short standard answer of every web service. 200 means success, 422 means that the request did not pass validation, and 503 means that the service cannot answer at the moment. The test client calls the application locally. It exercises routing, JSON decoding, schema validation and response serialisation (turning the result back into JSON text). It does not measure the behaviour of a deployed server under network load. The boundary matters because a request that parses successfully can still be scientifically implausible. A lag measured at another bridge would have the right type and might pass every range check. Document that semantic restriction.

:::widget serve-boundary Follow a simulated request
Change the hour and lag validity. Follow the route taken through validation and prediction.
:::

:::predict What happens if the client supplies an hour outside the clock range?
The validation layer rejects the request before the prediction function executes. Inspect the response in the following test.
:::

```python run
for payload in [{"hour":24,"lag":20},{"hour":8,"lag":-2},
                {"hour":"8","lag":20},{"hour":8}]:
    r = client.post("/predict",json=payload)
    print(payload,r.status_code)
    assert r.status_code==422
```

Tests for invalid requests are just as important as the test for the expected request. The user may omit a field because their measurement has not arrived. Filling that gap with zero would confuse unknown traffic with observed zero traffic. Return a validation error and let the caller decide whether to wait for data or use a separately documented fallback model.

:::exercise Test semantic consistency
Send a valid request and compare the returned prediction to calling the model function directly. Also send an unexpected key and check the response.
---solution---
```python run
payload = {"hour":17,"lag":200}
r = client.post("/predict",json=payload)
assert r.status_code==200
assert np.isclose(r.json()["prediction"],forecast([17],[200])[0])
print(r.json())
r = client.post("/predict",json={**payload,"future_count":800})
print(r.status_code)
assert r.status_code==422
```
The equality check connects the service interface to the actual prediction pipeline. Rejecting unexpected fields makes errors visible when a consumer assumes that the service accepts a feature that it does not use. The test still needs realistic requests from the intended consumer.
:::

## Save the predictor and its meaning {#artifact}

The service must answer tomorrow without fitting the model again, so you save the fitted model in a file. Such a saved result is called an **artefact**. The danger is a file that loads without any error and then gives wrong numbers, because the code around it has changed since the file was written.

A model file permits the prediction process to start without repeating training. It should preserve the fitted estimator and every fitted transformation. If your feature function changes after training, the old coefficients may receive coordinates in a different order. A file that loads successfully can therefore produce incorrect predictions. Keep the feature contract and the software versions alongside the estimator.

Pickle and joblib are Python tools that write an object into a file (serialisation) and build the object again from the file (deserialisation). Pickle and joblib can reconstruct Python objects, including objects that execute code when loaded. Only load artefacts from sources you trust. A filename or extension does not prove that the content is safe. A service should never accept arbitrary uploaded model files and deserialise them.

```python run
import hashlib
import pickle
import sklearn
from pathlib import Path
path = Path("data/clean/bridge-model.pkl")
path.parent.mkdir(parents=True,exist_ok=True)
path.write_bytes(pickle.dumps(model))
digest = hashlib.sha256(path.read_bytes()).hexdigest()
print("sha256",digest)
print("scikit-learn",sklearn.__version__)
restored = pickle.loads(path.read_bytes())
assert np.allclose(restored.predict(features([8],[200])),
                   model.predict(features([8],[200])))
print("same predictions on probe")
```

This round trip loads an artefact created locally in the same example. The long `sha256` value is a hash: a short fingerprint computed from every byte of the file, so that in practice a file with one changed byte gets a different value. A hash detects unexpected byte changes if you have a trusted reference hash. It does not establish that an unknown author is trustworthy. A model's identity should include the feature recipe and training snapshot as well as the serialised coefficients. Consider formats designed for more restricted interchange, such as [skops](https://skops.readthedocs.io/) or [ONNX](https://onnx.ai/). Check which estimator operations and preprocessing steps your chosen format supports.

:::exercise Detect an input contract mismatch
Compute a prediction using the correct feature order and one with the lag and sine columns exchanged. Could the estimator detect the error?
---solution---
```python run
a = features([8],[200])
print(a)
print(model.predict(a).round(2))
print(model.predict(a[:,[2,1,0]]).round(2))
```
Both matrices have the expected shape. The estimator multiplies them by the same coefficient vector. It cannot infer that the units were exchanged, so a plausible numeric response is insufficient evidence. Preserve feature construction in a function and test it using known examples.
:::

## Health and observability {#monitor}

A service can go wrong without stopping. It keeps answering, and the answers get worse because a sensor was replaced or people changed their habits. No error message appears, so you must decide beforehand what to watch.

A health endpoint answers whether the application can respond. Readiness is a separate question about whether the required model and dependencies are available. An application can return a health response even when its model file is missing, unless the health logic checks that condition. The teaching app fits before constructing its routes, so a fitting failure prevents normal startup.

```python run
r = client.get("/health")
print(r.status_code,r.json())
assert r.json()["ready"] and r.json()["model"]==MODEL_ID
saved_model = model
try:
    model = None
    assert client.get("/health").status_code == 503
    assert client.post("/predict",json={"hour":8,"lag":200}).status_code == 503
    print("Unavailable model rejected")
finally:
    model = saved_model
```

A request log can contain a timestamp, route, status, model identifier and duration. These fields help distinguish a rise in invalid requests from an increase in prediction errors. Avoid storing raw request bodies by default. They may contain personal data or secrets added by a caller. Restrict access to logs and decide when to discard them.

Monitoring is the process of looking for changes after the service begins operating. Input drift means the distribution of inputs changes (which values occur and how often, see [Distribution](chance.html#distribution)). Concept drift means the relationship between inputs and outcomes changes. A sensor replacement could alter recorded lag counts. A change in commuting patterns could change the relationship between past and future traffic. Neither type of drift is automatically fatal to a predictor, but both merit investigation.

```python run
period = d.timestamp.dt.month
for m in [1,7,12]:
    a = d[period.eq(m)]
    residual = forecast(a.hour,a.lag)-a.total
    print(m,round(a.lag.mean(),1),round(abs(residual).mean(),1))
```

Each row shows a month, the mean lag in that month and the mean absolute error, which is the average size of the difference between forecast and recorded count. These are historical training-period diagnostics. They demonstrate quantities you can monitor, but they are not estimates of errors on unseen future data. In production you may be able to observe inputs immediately while outcomes arrive later. Join predictions to their eventual outcomes using a timestamp and horizon identifier. Avoid comparing predictions for different target times.

:::widget serve-drift Simulated monitoring window
Shift the recent input distribution and watch the overlap with the training period shrink. Compare a mean alarm with the actual distribution.
:::

A change in the input mean is an inexpensive alarm. Its interpretation depends on sample size, seasonality and the expected variability. Compare weekday mornings with similar historical weekday mornings. If you compare a weekend with a working day, you may raise an alarm about a normal feature of the system. A stable input mean also cannot rule out changes in variance or dependence.

:::exercise Separate drift from accuracy
Compare the mean lag and mean absolute error in two chronological parts of the historical training data. Explain what you would need for an honest deployment estimate.
---solution---
```python run
for a in [d.iloc[:len(d)//2],d.iloc[len(d)//2:]]:
    print(round(a.lag.mean(),2),round(abs(forecast(a.hour,a.lag)-a.total).mean(),2))
```
The diagnostics summarise different windows. Since both were used to fit the estimator, the measured errors reflect training performance. Fit on the earlier window alone and record predictions on later observations to approximate a deployment evaluation.
:::

## Package the application {#package}

Your application runs on your laptop because Python and the libraries are already installed there. Another computer has none of them. This section is a wider view: the course never asks you to build a container, and you can read it only to know what the words mean when you meet them.

A container image describes a filesystem and execution environment for a process. A Dockerfile is a recipe for constructing that image. The following example assumes that you have saved the app as `app.py` and prepared a pinned requirements file containing the dependencies required by that app. Include the trusted model artefact and its feature code in the build context (the folder whose files the build is allowed to copy). The following self-contained application loads the saved estimator without retraining. Save it as `app.py` beside the Dockerfile.

```python
import pickle
import numpy as np
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

with open("model.pkl", "rb") as file:
    model = pickle.load(file)  # trusted artefact created by you

class Request(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    hour: int = Field(ge=0, le=23)
    lag: int = Field(ge=0)

def estimate(hour, lag):
    phase = hour * 2 * np.pi / 24
    return float(max(0, model.predict([[np.sin(phase),
                                       np.cos(phase), lag]])[0]))

app = FastAPI()
@app.get("/health")
async def health():
    if model is None or not np.isfinite(estimate(8, 200)):
        raise HTTPException(503, "Model unavailable")
    return {"ready": True, "model": "bridge-ridge-historical"}

@app.post("/predict")
async def predict(request: Request):
    if model is None:
        raise HTTPException(503, "Model unavailable")
    return {"prediction": estimate(request.hour, request.lag),
            "model": "bridge-ridge-historical"}
```

The feature order and clipping are identical to the training example. Use explicit image versions or digests in a reproducible deployment.

```text
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py /app/app.py
COPY data/clean/bridge-model.pkl /app/model.pkl
USER 65534
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
```

This is a deployment recipe to adapt, not a command to run in the course environment. The base image supplies Python. The working directory specifies where copied files live. The installation step adds the dependencies into the image rather than changing your laptop. The user instruction selects an unprivileged identity. The command starts the application process. Binding to all interfaces inside a container allows an explicitly configured host port to reach the service. It is not an authentication mechanism.

Keep the build context small. Do not copy credential files, private data, experiment logs or the whole home directory. Never include service passwords in the image recipe. Provide credentials at runtime through the deployment environment. A public service also needs appropriate authentication and access control, request limits and an encrypted transport if sensitive information travels over the network. The teaching example is intended for local testing.

## Check your boundary {#checks}

:::quiz
A planner needs a daily file of forecasts and no interactive requests. Which interface has the fewest additional service responsibilities?
- [x] A scheduled batch job. :: It prepares the complete output when needed without maintaining an interactive request server.
- [ ] A public prediction API. :: This introduces network availability and request handling beyond the stated daily file requirement.
- [ ] A separate server for every record. :: Starting individual servers adds overhead without improving the batch result.
- [ ] A notebook open permanently. :: Its interactive state is harder for a scheduled consumer to reproduce.
:::

:::quiz
A strict request expects an integer hour. The caller sends a string containing digits. What should this app do?
- [ ] Convert it using the model. :: Validation happens before the model receives numeric feature coordinates.
- [x] Reject the request. :: The strict schema requires an integer and makes the caller correct the representation.
- [ ] Set the hour to midnight. :: This changes the meaning of the request without evidence of the intended value.
- [ ] Remove the hour column. :: The model requires its cyclic coordinates and cannot infer the omitted phase.
:::

:::quiz
A request contains a valid integer lag from a different bridge. The schema checks only type and non-negativity. What follows?
- [ ] The request is automatically rejected. :: The schema has no field identifying the measurement source.
- [ ] The prediction is guaranteed accurate. :: A valid type provides no evidence about suitability of the measurement source.
- [x] The schema may accept an unsuitable input. :: Semantic provenance requires a separate contract beyond the numeric field constraints.
- [ ] The estimator detects the city. :: The supplied coordinates contain no explicit information about measurement location.
:::

:::quiz
A stranger sends a joblib model file. You have no reason to trust its author. What action is appropriate?
- [ ] Load it to inspect its parameters. :: Deserialisation can execute code before you ever see the parameters.
- [ ] Rename it before loading. :: The filename has no effect on the executable content of the serialised object.
- [ ] Compute its hash and load it. :: Without a trusted reference, a hash does not establish the author's trustworthiness.
- [x] Avoid loading the artefact. :: Unknown serialised Python objects can execute arbitrary code during deserialisation.
:::

:::quiz
The model expects feature coordinates in a fixed order. An array with the same shape exchanges them. What can happen?
- [x] It returns an incorrect numeric result. :: Matrix dimensions can still agree even when the columns have different semantic meanings.
- [ ] It must throw a shape error. :: The exchange leaves the dimensions unchanged, so shape validation cannot detect it.
- [ ] It automatically recovers the original order. :: An unnamed numeric array does not supply the semantic identity of its columns.
- [ ] Every regression prediction stays unchanged. :: Different coordinates generally have different coefficients and affect predictions differently.
:::

:::quiz
A health route returns success while the separately loaded predictor has failed. What is missing?
- [ ] A more complicated regression. :: Model complexity does not change whether readiness is checked by the health route.
- [x] A readiness check for the actual dependency. :: The route should establish that the predictor is available before advertising readiness.
- [ ] A different response colour. :: Presentation does not establish that predictions can be produced.
- [ ] A larger training sample. :: Training sample size cannot fix the route's missing dependency check.
:::

:::quiz
Recent input means change but outcomes have not arrived. Which claim is supported?
- [ ] Prediction error definitely increased. :: Outcomes are required to compute prediction error in the recent period.
- [ ] The relationship between input and output definitely changed. :: Input summaries alone do not describe conditional outcome distributions.
- [x] The observed input summary changed. :: This is an input drift signal whose meaning depends on variability and expected seasonality.
- [ ] The predictor must be replaced. :: An investigation is needed to determine how the distribution change affects performance.
:::

:::quiz
You want to diagnose frequent invalid requests without retaining potentially sensitive payloads. What can you record?
- [ ] All request headers. :: Headers may contain credentials and other sensitive consumer information.
- [ ] Entire request bodies. :: These can contain private fields and are unnecessary for simple status counts.
- [ ] The user's password with each error. :: Credentials must be protected and do not help quantify validation failures.
- [x] Route, status and model identifier. :: These describe the service event without retaining the raw input payload.
:::

## Key terms {#terms ref}

:::cards
- Script :: Programme run explicitly to produce a result.
- Batch job :: Processing a collection of inputs together.
- API :: Defined interface for programme-to-programme requests.
- Schema :: Rules for the structure and values of an input.
- Strict validation :: Rejecting values of the wrong declared type.
- Serialisation :: Encoding an artefact for storage or transfer.
- Hash :: Digest identifying particular bytes.
- Health :: Evidence that the process can respond.
- Readiness :: Evidence that required service dependencies are available.
- Input drift :: Change in input distribution.
- Concept drift :: Change in the conditional outcome distribution.
- Container image :: Packaged filesystem and execution environment.
:::
