"""Recompute metrics and verify data isolation, checkpoint selection and app hashes."""
from pathlib import Path
import csv
import argparse
import hashlib
import json
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score

ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument('--app-root', type=Path, default=ROOT.parents[1])
parser.add_argument('--skip-app-check', action='store_true', help='For standalone research replays without the original app checkout.')
args = parser.parse_args()
PROJECT = args.app_root
snapshot = json.loads((ROOT / 'app_snapshot.json').read_text())
changed = [] if args.skip_app_check else [p for p,h in snapshot.items() if not (PROJECT/p).exists() or hashlib.sha256((PROJECT/p).read_bytes()).hexdigest() != h]
assert not changed, changed
with (ROOT / 'data/manifest.csv').open() as stream:
    manifest = list(csv.DictReader(stream))
for a,b in [('train','validation'), ('train','test'), ('validation','test')]:
    for key in ['path','pixel_sha256','group_id']:
        assert not ({r[key] for r in manifest if r['split']==a} & {r[key] for r in manifest if r['split']==b})
results = json.loads((ROOT / 'runs/test_evaluation.json').read_text())
protocol = json.loads((ROOT / 'protocol.json').read_text())
for seed in protocol['training_seeds']:
    complete = json.loads((ROOT/f'runs/seed_{seed}/training_complete.json').read_text())
    history = pd.read_csv(ROOT/f'runs/seed_{seed}/history.csv')
    ordered = history.sort_values(['validation_macro_f1','validation_loss'], ascending=[False,True])
    assert complete['selected_epoch'] == int(ordered.iloc[0].epoch)
    assert hashlib.sha256((ROOT/f'runs/seed_{seed}/best_model.pt').read_bytes()).hexdigest() == complete['checkpoint_sha256']
    pred = np.load(ROOT/f'runs/mobilenet_seed_{seed}_predictions.npz')
    y, p = pred['y_true'], pred['probabilities']
    assert np.array_equal(y, [int(r['label']) for r in manifest if r['split']=='test'])
    assert len(y) == sum(r['split']=='test' for r in manifest)
    assert np.allclose(p.sum(1),1,atol=1e-5)
    recorded = results['models'][f'mobilenet_seed_{seed}']
    assert abs(recorded['accuracy'] - accuracy_score(y,p.argmax(1))) < 1e-12
    assert abs(recorded['macro_f1'] - f1_score(y,p.argmax(1),average='macro',zero_division=0)) < 1e-12
    assert np.array_equal(confusion_matrix(y,p.argmax(1)),recorded['confusion_matrix'])
    csv_rows = pd.read_csv(ROOT/f'runs/mobilenet_seed_{seed}_predictions.csv')
    assert csv_rows.path.tolist() == [r['path'] for r in manifest if r['split']=='test']
    assert csv_rows.group_id.tolist() == [r['group_id'] for r in manifest if r['split']=='test']
    assert csv_rows.predicted_class.tolist() == [results['classes'][i] for i in p.argmax(1)]
frozen = np.load(ROOT/'runs/frozen_feature_logistic_predictions.npz')
assert abs(accuracy_score(frozen['y_true'],frozen['probabilities'].argmax(1))-results['models']['frozen_feature_logistic']['accuracy']) < 1e-12
assert abs(f1_score(frozen['y_true'],frozen['probabilities'].argmax(1),average='macro',zero_division=0)-results['models']['frozen_feature_logistic']['macro_f1']) < 1e-12
assert results['manifest_sha256'] == hashlib.sha256((ROOT/'data/manifest.csv').read_bytes()).hexdigest()
assert results['protocol_sha256'] == hashlib.sha256((ROOT/'protocol.json').read_bytes()).hexdigest()
report = {'app_files_verified_unchanged': 0 if args.skip_app_check else len(snapshot),
          'app_check_skipped': args.skip_app_check, 'changed_app_files': changed,
          'split_overlap': 0, 'seeds_verified': protocol['training_seeds'],
          'metrics_recomputed_from_saved_probabilities': True,
          'checkpoint_selection_uses_validation_only': True}
(ROOT/'evidence_verification.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
