# App output versus ground truth

This experiment calls the **existing app's identification code**, not the
separately trained MobileNet classifier. Application source, provider selection,
prompts, schema, evidence checks and credentials are not modified.

## Comparison

For each image:

1. Retain its author-supplied dataset label as ground truth.
2. Pass its pixels through the app's existing `decode_image` preprocessing.
3. Call `generate` with the app's unchanged `ANALYSIS_PROMPT`, `ANALYSIS_SCHEMA`
   and provider fallback configuration.
4. Apply the app's `Analysis` validation and `check_identification` evidence gate.
5. Save the raw response, final app answer, model, fallbacks, duration and label.
6. Compare the final category with the predeclared mapped dataset category.

No correct label, dataset class, filename, object hint, municipality or user
confirmation is provided to the AI. Blender is not executed. The Android UI,
camera framing and complete model-generation pipeline are not measured by this
backend identification experiment.

## Frozen data and label mapping

All 378 images in the existing held-out TrashNet manifest are included. The split
manifest and application files are fingerprinted before requests. The cohort is
frozen in `cohort.json` and its hash is recorded in `protocol.json`.

| Author dataset label | Expected app category | Test images |
|---|---|---:|
| Cardboard | Paper | 61 |
| Paper | Paper | 89 |
| Plastic | Plastic | 72 |
| Metal | Metal | 60 |
| Glass | Glass | 75 |
| Trash | No defensible one-to-one mapping | 21 |

Therefore all 378 outputs are recorded, but only 357 have mapped category ground
truth. The heterogeneous `trash` class is **not** equated with the app's Unknown,
Organic or Composite categories. Its 21 outputs are diagnostic records, excluded
from category accuracy. Dataset annotations are not independently relabeled.

This covers the four material categories represented by mapped dataset labels.
It does not cover every real-world item or validate electronics, organics,
composites, product identity, biodegradability or municipal collection rules.
Those require additional independently labeled examples.

The cohort is held out from the local MobileNet training experiment. The remote
providers' pretraining data are unknown, so it cannot be guaranteed that these
public images were unseen by those providers. Newly captured, independently
labeled phone images are still needed for a stronger application evaluation.

The dataset labels are a reference for material-label **agreement**, not an
infallible judgment of the app's richer sorting rules. For example, the app can
assign Composite to a lined carton that TrashNet labels cardboard. Under the
frozen mapping this is a disagreement; it does not by itself prove that the
app's composite-material judgment is wrong. The final report must state this
taxonomy limitation and retain the original author labels without relabeling
test examples after seeing predictions. Direct disposal correctness requires
independent review using the app's own category definitions and local rules.

## Metrics and failures

Report all-request correct fraction, category accuracy on valid responses,
macro F1 across the four truth categories, the confusion matrix, per-class
precision/recall/F1, Unknown/needs-another-view coverage and service errors.
Never report accepted-only accuracy without the accepted coverage and overall
result. Predictions of an out-of-scope category are errors for mapped examples.

The app's own provider fallbacks remain active; the actual returned model and
fallbacks are recorded for every sample. Individual failed samples are not
retried to obtain a favorable answer. If all providers are unavailable, the
batch stops and remaining images stay pending. Running again resumes only the
unattempted cohort. Early partial results are **not a final accuracy estimate**.

## Execute on this PC

From `D:\arvr_project`:

```powershell
.\experiments\waste_recognition\.venv\Scripts\python.exe experiments\app_output_evaluation\evaluate_app.py prepare
.\experiments\waste_recognition\.venv\Scripts\python.exe -u experiments\app_output_evaluation\evaluate_app.py run
.\experiments\waste_recognition\.venv\Scripts\python.exe experiments\app_output_evaluation\evaluate_app.py report
```

`prepare` preserves an existing protocol. `run --limit 4` is a small connectivity
check whose records remain in the full evaluation, rather than being discarded.
The remaining run resumes without duplicate requests. Provider credentials are
read through the existing backend settings and are not stored in this folder.
Actual inference needs internet and working account quotas. Do not share `.env`.

`run --workers 2` supports two concurrent test requests, matching the existing
backend's two-worker limit without changing that backend. The first 50 responses
were collected serially; the evaluator was restarted in the one-second gap after
saving response 50, and the remainder uses two workers for throughput. This
operational restart is recorded in `execution_events.json`; no received answer
was discarded or retried. Later records include `test_workers`. Provider mixture
and service errors can depend on rate limits, so this is not a latency or single-
user availability benchmark. Inputs, prompts, cohort and scoring remain fixed.

Two short concurrent batches each encountered a Gemini 503 while another
request completed. `run_remaining.py` therefore returns to serial requests,
retains both failed samples and backs off 45 seconds after outages. It stops
after three consecutive outage-limited serial batches with fewer than three
successful outputs each. No final plots are made unless all 378 records exist.
Operational changes and outage boundaries are recorded in `execution_events.json`.

`comparison.csv` is the readable per-image answer sheet; `responses/*.json`
retains the underlying evidence; `results.json` states completeness and metrics.
`app_files_verified_unchanged` checks the original 94 source/configuration files.

## Paper wording

The earlier MobileNetV3 result is an independent transfer-learning baseline.
It must not be substituted for app accuracy. Any app result should explicitly
name this unchanged backend identification stage, the mapped four-category
task, the test sample count, response coverage and provider mixture. Only a
completed cohort should be presented as the planned dataset evaluation.
