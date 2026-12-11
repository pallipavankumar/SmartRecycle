"""Write the measured report and package after the full frozen test finishes."""
from pathlib import Path
import json
import shutil
import zipfile

ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parents[1]
BASE=PROJECT/'experiments/waste_recognition'
result=json.loads((ROOT/'results.json').read_text())
assert result['complete'] and result['attempted']==378
assert result['app_files_verified_unchanged']==94
uncertainty=json.loads((ROOT/'uncertainty.json').read_text())
lo,hi=uncertainty['all_request_accuracy_95_percentile_group_bootstrap_interval']
def pct(v):return 'undefined' if v is None else f'{100*v:.2f}%'
report=f'''# Actual app output compared with dataset labels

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
| All-image requests | {result['attempted']} |
| All-image service/validation failures | {result['all_service_errors']} |
| Mappable image requests | {result['scorable_attempted']} |
| Valid mappable responses | {result['scorable_valid_responses']} |
| Correct mapped-category decisions | {result['scorable_correct']} |
| Agreement across all mappable requests, failures retained | {pct(result['all_request_correct_fraction'])} |
| Agreement among valid mappable responses | {pct(result['category_accuracy_valid_responses'])} |
| Macro F1, four truth categories, all requests | {uncertainty['macro_f1_all_requests']:.4f} |
| Non-Unknown/no-further-view coverage among valid responses | {pct(result['accepted_coverage_among_valid'])} |
| Agreement conditional on that coverage | {pct(result['accepted_only_category_accuracy'])} |
| Group-bootstrap 95% interval, all-request agreement | {pct(lo)} to {pct(hi)} |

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
'''
(ROOT/'FINAL_REPORT.md').write_text(report,encoding='utf8')
out=PROJECT/'output/research';out.mkdir(exist_ok=True)
package=out/'SmartRecycle_Actual_App_Evaluation.zip'
with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED) as z:
    for p in ROOT.rglob('*'):
        if p.is_file() and p.suffix in {'.py','.md','.json','.csv','.png','.pdf'} and '__pycache__' not in p.parts:
            z.write(p,Path('evaluation')/p.relative_to(ROOT))
    z.write(BASE/'data/TRASHNET_LICENSE.txt','evaluation/TRASHNET_LICENSE.txt')
    z.write(BASE/'data/TRASHNET_README.md','evaluation/TRASHNET_README.md')
    for row in json.loads((ROOT/'cohort.json').read_text()):
        z.write(BASE/row['path'],f"evaluation/input_images/{row['id']}.jpg")
with zipfile.ZipFile(package) as z:assert z.testzip() is None
print('Complete measured report:',ROOT/'FINAL_REPORT.md')
print('Evidence package:',package)
