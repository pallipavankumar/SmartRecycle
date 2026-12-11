"""Package measured evidence and the new paper without touching application files."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import zipfile
import pymupdf

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[1]
PAPER = PROJECT/'output/latex/SmartRecycle_IEEE_Recognition_Results'
OUT = PROJECT/'output/research'
OUT.mkdir(parents=True, exist_ok=True)
results = json.loads((ROOT/'runs/test_evaluation.json').read_text())
verification = json.loads((ROOT/'evidence_verification.json').read_text())
assert verification['app_files_verified_unchanged'] == 94
assert verification['app_check_skipped'] is False
primary = results['models']['mobilenet_seed_2026']
mean = results['seed_summary']

summary = f'''# Measured recognition results

Completed 26 October 2026. This is an independent public-dataset experiment;
the trained classifier is **not integrated into the current app**.

| Measure | Result |
|---|---:|
| Primary test accuracy | {100*primary['accuracy']:.2f}% ({primary['correct']}/{primary['n']}) |
| Primary macro F1 | {primary['macro_f1']:.4f} |
| Primary weighted F1 | {primary['weighted_f1']:.4f} |
| Primary balanced accuracy | {100*primary['balanced_accuracy']:.2f}% |
| Primary Matthews correlation coefficient | {primary['mcc']:.4f} |
| Three-seed mean accuracy | {100*mean['accuracy']['mean']:.2f}% |
| Three-seed accuracy sample SD | {100*mean['accuracy']['sample_sd']:.2f} percentage points |
| Frozen-feature logistic baseline accuracy | {100*results['models']['frozen_feature_logistic']['accuracy']:.2f}% |
| Training-majority baseline accuracy | {100*results['models']['train_majority']['accuracy']:.2f}% |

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
'''
(ROOT/'RESULTS.md').write_text(summary,encoding='utf8')

paper_readme = '''# IEEE manuscript with independent recognition evidence

Compile `main.tex` with pdfLaTeX twice, Tectonic, or Overleaf. Keep `images/`
beside the source. Required packages are standard LaTeX packages declared in
the preamble. The document is 11 A4 pages in IEEE conference double-column
format; verify your target conference's page limit before submission.

All measured recognition values come from the separately trained TrashNet
experiment. They are not a direct accuracy estimate of the app's current
provider service. Existing app code is unchanged. Original 45 literature
entries are preserved, plus the MobileNetV3 methodology citation (46 total).
Captions are short; interpretation is in content paragraphs outside floats.

The research package contains training code, trained weights, split manifests,
predictions, metrics, plots, provenance and integrity checks. See its experiment
README and RESULTS.md. The earlier submission paper was not overwritten.
'''
(PAPER/'README.md').write_text(paper_readme,encoding='utf8')

source = (PAPER/'main.tex').read_text(encoding='utf8')
assert len(re.findall(r'\\bibitem\{',source)) == 46
assert len(re.findall(r'\\begin\{figure\}',source)) == 9
assert len(re.findall(r'\\begin\{table\}',source)) == 6
assert r'\mathbf{1}' in source and '92.06' in source
log = (PAPER/'main.log').read_text(encoding='utf8',errors='replace')
assert not re.search(r'Overfull|LaTeX Warning:.*undefined|Undefined control sequence',log)
pdf = pymupdf.open(PAPER/'main.pdf')
assert len(pdf)==11
all_text='\n'.join(p.get_text() for p in pdf)
assert '\ufffd' not in all_text and '??' not in all_text
for label in ['Fig. 1.','Fig. 2.','Fig. 3.','Fig. 4.','Fig. 5.','Fig. 6.','Fig. 7.','Fig. 8.','Fig. 9.']:
    assert label in all_text,label
font_ids={font[0] for page in pdf for font in page.get_fonts()}
assert all(len(pdf.extract_font(font_id)[3])>0 for font_id in font_ids)
pdf.close()
final_pdf=PROJECT/'output/pdf/SmartRecycle_AR_With_Recognition_Results.pdf'
shutil.copy2(PAPER/'main.pdf', final_pdf)

paper_files=[PAPER/'main.tex',PAPER/'README.md',PAPER/'recognition_metrics.json',*sorted((PAPER/'images').glob('*'))]
source_zip=OUT/'SmartRecycle_Recognition_Paper_Source.zip'
with zipfile.ZipFile(source_zip,'w',zipfile.ZIP_DEFLATED) as z:
    for path in paper_files:z.write(path,Path('paper')/path.relative_to(PAPER))

evidence_files=[*sorted(ROOT.glob('*.py')),*sorted(ROOT.glob('*.md')),
                ROOT/'protocol.json',ROOT/'requirements.txt',ROOT/'requirements-observed.txt',ROOT/'weight_provenance.json',
                ROOT/'app_snapshot.json',ROOT/'evidence_verification.json',ROOT/'training.log',ROOT/'evaluation.log']
evidence_files += [p for p in (ROOT/'data').glob('*') if p.is_file() and p.suffix in {'.csv','.json','.txt','.md'}]
evidence_files += [p for folder in ['runs','figures','tables'] for p in (ROOT/folder).rglob('*')
                   if p.is_file() and p.suffix in {'.json','.csv','.npz','.pt','.pdf','.png'}]
package=OUT/'SmartRecycle_Recognition_Research_Package.zip'
with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED) as z:
    for path in evidence_files:z.write(path,Path('experiment')/path.relative_to(ROOT))
    for path in paper_files:z.write(path,Path('paper')/path.relative_to(PAPER))
    z.write(final_pdf,Path('paper')/final_pdf.name)
    z.writestr('PACKAGE_README.txt',
        'Start with experiment/RESULTS.md and experiment/README.md.\n'
        'Actual trained models: experiment/runs/seed_*/best_model.pt.\n'
        'Source data images and pretrained weights are omitted; prepare_data.py downloads the pinned author dataset.\n'
        'The package includes the split manifest, all predictions, training histories, metrics and plot code.\n'
        'For standalone metric verification, run verify_evidence.py --skip-app-check.\n'
        'That flag explicitly disables the app-preservation check; the original verified report remains in this archive.\n'
        'To check the current app checkout, run verify_evidence.py --app-root D:\\arvr_project.\n'
        'Do not overwrite the recorded runs to try different training settings; use a separate experiment directory.\n')
audit={'pages':11,'figures':9,'tables':6,'references':46,'all_pdf_fonts_embedded':True,
       'undefined_references':False,'overfull_boxes':False,'app_files_unchanged':94,
       'artifacts':{str(p.relative_to(PROJECT)):{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
                    for p in [final_pdf,source_zip,package]}}
(OUT/'publication_audit.json').write_text(json.dumps(audit,indent=2))
print(json.dumps(audit,indent=2))
