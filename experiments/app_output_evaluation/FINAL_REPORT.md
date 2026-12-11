# Actual app output compared with dataset labels

**This test uses the existing app's backend identification functions, not the
separately trained MobileNet model.** No application code, provider settings,
prompts or evidence checks were changed. All 94 fingerprinted source/configuration
files remain unchanged.

## Results

All 378 fixed test images were attempted. Of these, 357 have a predeclared app
material mapping; 21 heterogeneous trash images are diagnostic only. The app
received only each image, with no label, filename, hint or user confirmation.

| Measure | Measured value |
|---|---:|
| All-image requests | 378 |
| All-image service/validation failures | 10 |
| Mappable image requests | 357 |
| Valid mappable responses | 347 |
| Correct mapped-category decisions | 314 |
| Agreement across all mappable requests, failures retained | 87.96% |
| Agreement among valid mappable responses | 90.49% |
| Macro F1, four truth categories, all requests | 0.9300 |
| Non-Unknown/no-further-view coverage among valid responses | 91.64% |
| Agreement conditional on that coverage | 95.28% |
| Group-bootstrap 95% interval, all-request agreement | 84.49% to 91.29% |

## Interpretation

This is agreement with mapped author labels for Paper (cardboard and paper),
Plastic, Metal and Glass. It is not accuracy for all eight app categories or all
real-world waste items. Some lined packages can be Composite under the app's
rules while carrying a single-material author label. Such disagreements are
retained; dataset labels are not changed after inspecting predictions.

Trash is not mapped to Unknown, Organic or Composite. No independent truth exists
here for exact product names, electronics, biodegradability, collection rules or
3D reconstruction. The images were held out from local MobileNet training, but
remote-provider pretraining exposure is unknown. The Android camera interface,
full Blender generation and physical AR tracking are not evaluated by this test.

Training curves and the earlier 92.06% score belong to the separate MobileNet
baseline. They must not be described as the existing app's training or accuracy.

## Reproducible evidence

`comparison.csv` shows original labels and actual app outputs for every image.
`responses/*.json` retains raw/final analysis, returned provider/model, timing and
fallbacks. `cohort.json` and `protocol.json` freeze image identities and scoring.
`figures/` contains the complete confusion matrix and class metrics. The first
six comparison images are examples only, chosen by the frozen order.

The provider mixture is evaluated as returned by the existing fallback logic.
The first 50 responses were serial, two short two-worker batches produced
provider 503 failures, and remaining requests returned to serial execution.
Every received response/failure is retained; no failed sample is retried to
improve its answer. Operational restarts are in `execution_events.json`.
This is not a single-user latency or availability benchmark.

The conference paper should present this as a separate actual-app identification
evaluation, clearly distinct from the trained baseline. Direct phone captures
with independently reviewed labels are the next step for electronics, organic
and composite items and for application-specific sorting correctness.
