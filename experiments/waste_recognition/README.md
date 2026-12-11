# Independent waste-recognition experiment

This is a research experiment alongside SmartRecycle AR / The Recycle App. It does
not replace the app's Reka/Groq/Gemini analysis, change its routes, rebuild the APK,
alter its USB connection or use provider API keys. `app_snapshot.json` and
`evidence_verification.json` document the unchanged app files.

## What this measures

Image-level classification into TrashNet's six labels: cardboard, glass, metal,
paper, plastic and trash. This is material-category recognition under the public
dataset's mostly white-background conditions. It does **not** establish exact
product identification, CMF Buds or electronics accuracy, biodegradable labels,
collection suitability, live-camera performance, 3D accuracy or learning gains.
The trained weights are not installed in the existing app.

The classifier is MobileNetV3-Small initialized from official ImageNet weights,
then trained with a new six-output head and fine-tuned on the training partition.
It is transfer learning, not a network trained from random initialization.

## Data integrity and protocol

- Author source: https://github.com/garythung/trashnet
- Dataset revision: `6fa2b878c6c1b4304b91109070ce0edf9279bb31`.
- Original archive SHA256:
  `0bf472790f8b20e5c950d5b5012a9d38af0d3392efd65f8ce171334fc16b07c2`.
- Keep the author's MIT license in `data/TRASHNET_LICENSE.txt` and cite Yang and
  Thung's original report when using the data.
- The audit excludes all six files in three identical-image pairs with conflicting
  labels. It does not select the supposedly correct label or remove misclassified
  test examples after training.
- Twenty near-image pairs are grouped using the hash thresholds in `protocol.json`.
  Hash groups, decoded pixels and paths do not overlap across partitions.
- The frozen manifest has 1,764 training, 379 validation and 378 test images.
- The dataset has no physical-object identifiers. Hash grouping cannot prove that
  all photographs of the same physical object belong to one partition.
- Training seeds are 2026, 42 and 7. The primary seed is 2026, declared before
  test evaluation. All seeds use one fixed split.
- A maximum of 18 epochs, validation macro F1 selection and all hyperparameters
  are recorded before testing. Augmentation is restricted to training data.
- Test evaluation occurs only after all three validation-selected checkpoints
  exist. The program refuses to overwrite an existing test evaluation. Recreate
  plots and reports from the saved predictions instead of repeating test-driven
  model selection.

## Run on this PC

Use PowerShell from this directory. The isolated interpreter inherits the existing
scientific packages; no app dependencies were installed or changed.

```powershell
.\.venv\Scripts\python.exe prepare_data.py
.\.venv\Scripts\python.exe -u train_experiment.py train
.\.venv\Scripts\python.exe -u train_experiment.py evaluate
.\.venv\Scripts\python.exe plot_results.py
.\.venv\Scripts\python.exe verify_evidence.py
```

Training is resumable across *completed* seeds: those runs are skipped. A partial
seed is deliberately not silently overwritten. Preserve its records before any
separate restart. Software and hardware versions are saved in `runs/environment.json`.
Downloads and neural weights are stored inside this experiment, not app folders.

For a research-only single-photo demonstration:

```powershell
.\.venv\Scripts\python.exe predict.py "path\to\object.jpg"
```

This prints one of the six closed-set labels and its softmax scores. The scores
are not calibrated probabilities of correctness. An out-of-scope item or blank
frame can still receive a material label; do not present this CLI as unknown
detection or as a deployed app feature.

## Evidence to show the faculty

- `protocol.json`: the prespecified method and boundaries.
- `data/manifest.csv`, `data/summary.json`, `data/exclusions.json` and
  `data/near_duplicate_pairs.json`: data provenance and split audit.
- `runs/seed_*/history.csv`: actual training/validation curves.
- `runs/seed_*/best_model.pt`: actual trained checkpoints.
- `runs/seed_*/training_complete.json`: validation-selected epochs and hashes.
- `runs/test_evaluation.json`: all seed and baseline results, plus group-bootstrap
  intervals for the predeclared primary run.
- `runs/*_predictions.csv` and `runs/*_predictions.npz`: per-image decisions and
  probabilities used to recompute the scores.
- `tables/`: class supports, per-class precision/recall/F1, confusion matrix and
  comparison CSVs.
- `figures/`: publication PDF/PNG plots, including failures rather than only
  favorable examples. Example selection is deterministic and recorded in a CSV.
- `evidence_verification.json`: metric recomputation, split checks, checkpoint
  selection verification and unchanged-app checks.

The three training runs share the same 378 test examples. Their mean and sample
standard deviation describe training variation, not three independent datasets.
The primary 95% bootstrap intervals resample hash groups from this dataset; they
do not establish performance in other schools, backgrounds, lighting or devices.

## Use the research package on another PC

Extract the ZIP and open PowerShell in its `experiment` folder. For a CPU-capable
environment using Python 3.13:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe verify_evidence.py --skip-app-check
.\.venv\Scripts\python.exe predict.py "C:\path\to\object.jpg"
```

The portable requirements omit the CUDA build suffix; `requirements-observed.txt`
and `runs/environment.json` retain the exact CUDA environment used for the
recorded experiment. CPU prediction does not need Blender, a phone, a USB cable
or provider credentials. The prediction command is a research tool, not a change
to the app. On a different machine, `--skip-app-check` explicitly disables only
the app-file check; retain the original verification report before running it.

To reproduce the training as a new experiment, copy `prepare_data.py`,
`train_experiment.py`, `plot_results.py`, `predict.py`, `verify_evidence.py`,
`protocol.json`, the dependency files and `app_snapshot.json` to a new directory
with no `runs` folder. Prepare the data, train, then evaluate using the commands
above. Downloads require internet. CUDA is used when available, otherwise CPU.
Training duration and exact numerical results can differ with hardware and
software. Do not delete or tune against the supplied historical test results.

To recreate the example-image plot, first run `prepare_data.py` in the extracted
package to download the pinned source images; the archive omits full dataset
images and cached ImageNet weights. All numeric plots can be audited directly
from the supplied predictions and histories. The ready-to-compile manuscript is
in the sibling `paper` folder; `update_paper.py` additionally needs the original
project's earlier manuscript and is not needed to compile that supplied source.

## Paper and future app validation

`update_paper.py` creates a **new** manuscript under
`output/latex/SmartRecycle_IEEE_Recognition_Results`. It leaves the previous
submission paper intact, preserves all original 45 references and adds the
MobileNetV3 architecture citation as reference 46. Plot values and tables are read
from actual saved results. The original survey still covers its 45 works.

A direct claim about the current app needs a new, independently labeled camera
test set and evaluation of the deployed AI service. Include electronics, covers,
packaging, organic items, composites, empty scenes and uncertain cases. Record
top-level category accuracy, accepted-scan coverage, electronic-waste recall and
abstention behavior separately from this six-class public benchmark.
