# Measured recognition results

Completed 26 October 2026. This is an independent public-dataset experiment;
the trained classifier is **not integrated into the current app**.

| Measure | Result |
|---|---:|
| Primary test accuracy | 92.06% (348/378) |
| Primary macro F1 | 0.9032 |
| Primary weighted F1 | 0.9202 |
| Primary balanced accuracy | 89.74% |
| Primary Matthews correlation coefficient | 0.9026 |
| Three-seed mean accuracy | 91.98% |
| Three-seed accuracy sample SD | 0.15 percentage points |
| Frozen-feature logistic baseline accuracy | 87.04% |
| Training-majority baseline accuracy | 23.54% |

The 95% group-bootstrap interval for primary accuracy is 89.15%-94.93%.
All three runs use the **same 378 test images**, not 1,134 independent examples.

## Model and data

MobileNetV3-Small starts from official ImageNet weights, trains a new six-class
head, then fine-tunes the network. This is transfer learning. Seeds are 2026
(predeclared primary), 42 and 7. Checkpoint selection uses validation macro F1,
not test accuracy. Selected epochs are 13, 17 and 13, respectively.

TrashNet labels are cardboard, glass, metal, paper, plastic and trash. Of 2,527
source images, six conflicting-label identical images are excluded before
splitting. Retained splits are 1,764 training / 379 validation / 378 test.
Hash groups and decoded images do not overlap across splits. Physical-object
identifiers are unavailable, so object-disjointness cannot be established.

## What may be claimed

Under the recorded public-dataset protocol, the primary independently trained
material classifier obtained 92.06% test accuracy. The paper reports all three
seeds, baselines, per-class metrics, confidence intervals and errors.

This is **not a measured accuracy for the deployed app's AI service**, exact
product names, CMF Buds, electronics, mixed-material items, biodegradability,
blank-frame rejection, 3D resemblance, AR tracking or educational improvement.
The source images are mostly white-background pictures. No phone-camera
generalization claim is supported. Softmax outputs are not calibrated
probabilities that an item has been correctly identified.

## Evidence and app preservation

`runs/test_evaluation.json` contains the numeric results. Saved per-image CSV
and NPZ files allow recomputation. `runs/seed_*/best_model.pt` are the actual
trained checkpoints; histories, hashes and provenance are included. The six
publication plots each have PDF and PNG versions. Example images include
mistakes, selected deterministically rather than by appearance or confidence.

`verify_evidence.py` independently recomputed metrics and verified checkpoint
selection, split isolation and **94 unchanged app source/configuration files**.
No APK, API provider, backend route or USB configuration was changed.

## Paper

The new 11-page IEEE manuscript adds the methods, measured results, three plots
and two recognition tables. Original app examples and all 45 literature entries
are retained; the MobileNetV3 architecture adds one methodological reference
(46 references total). The earlier submission PDF and source remain intact.
