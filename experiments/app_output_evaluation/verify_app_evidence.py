"""Independently audit saved app outputs and recompute the final test metrics."""
from pathlib import Path
import csv
import hashlib
import json
import sys
sys.dont_write_bytecode=True
import numpy as np
from sklearn.metrics import accuracy_score,f1_score,confusion_matrix

ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parents[1]
BASE=PROJECT/'experiments/waste_recognition'
sys.path.insert(0,str(PROJECT))
from backend.server import Analysis,check_identification
protocol=json.loads((ROOT/'protocol.json').read_text())
cohort=json.loads((ROOT/'cohort.json').read_text())
result=json.loads((ROOT/'results.json').read_text())
assert result['complete'] and len(cohort)==378
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(ROOT/'cohort.json')==protocol['cohort_sha256']
assert sha(BASE/'data/manifest.csv')==protocol['source_manifest_sha256']
snapshot=json.loads((BASE/'app_snapshot.json').read_text())
assert len(snapshot)==94 and all(sha(PROJECT/p)==h for p,h in snapshot.items())
with (BASE/'data/manifest.csv').open(newline='') as stream:
    source={r['path']:r for r in csv.DictReader(stream) if r['split']=='test'}
assert len({r['id'] for r in cohort})==378 and {r['path'] for r in cohort}==set(source)
observed=[]
for row in cohort:
    assert row['source_label']==source[row['path']]['class']
    assert row['sha256']==source[row['path']]['sha256']==sha(BASE/row['path'])
    assert row['expected_app_category']==protocol['mapping'].get(row['source_label'])
    record=json.loads((ROOT/'responses'/f"{row['id']}.json").read_text(encoding='utf8'))
    assert all(record[k]==v for k,v in row.items())
    if record['status']=='ok':
        reproduced=check_identification(Analysis.model_validate(record['raw_analysis']),False).model_dump()
        assert reproduced==record['analysis']
    observed.append(record)
scored=[r for r in observed if r['expected_app_category'] is not None]
valid=[r for r in scored if r['status']=='ok']
assert len(scored)==357 and len(observed)-len(scored)==21
y=[r['expected_app_category'] for r in valid];p=[r['analysis']['category'] for r in valid]
correct=sum(r['expected_app_category']==r['analysis']['category'] for r in valid)
assert correct==result['scorable_correct']
assert abs(accuracy_score(y,p)-result['category_accuracy_valid_responses'])<1e-12
assert abs(correct/357-result['all_request_correct_fraction'])<1e-12
assert abs(f1_score(y,p,labels=protocol['classes_scored'],average='macro',zero_division=0)-result['macro_f1_four_ground_truth_categories'])<1e-12
assert confusion_matrix(y,p,labels=result['confusion_matrix_labels']).tolist()==result['confusion_matrix']
assert sum(r['status']!='ok' for r in observed)==result['all_service_errors']
with (ROOT/'comparison.csv').open(newline='',encoding='utf8') as stream:
    table={r['id']:r for r in csv.DictReader(stream)}
assert len(table)==378
for r in observed:
    assert table[r['id']]['predicted_category']==r.get('analysis',{}).get('category','')
    assert table[r['id']]['source_label']==r['source_label']
u=json.loads((ROOT/'uncertainty.json').read_text())
all_predictions=[r['analysis']['category'] if r['status']=='ok' else 'Service error' for r in scored]
assert abs(f1_score([r['expected_app_category'] for r in scored],all_predictions,labels=protocol['classes_scored'],average='macro',zero_division=0)-u['macro_f1_all_requests'])<1e-12
audit={'all_378_images_accounted_for':True,'scorable_images':357,'diagnostic_only_images':21,
       'raw_analysis_to_final_app_gate_reproduced':True,'metrics_recomputed':True,
       'cohort_and_data_hashes_verified':True,'app_files_verified_unchanged':94,
       'all_request_correct':correct,'all_request_agreement':correct/357,
       'valid_response_agreement':result['category_accuracy_valid_responses'],
       'all_request_macro_f1':u['macro_f1_all_requests'],'service_failures':result['all_service_errors']}
(ROOT/'evidence_audit.json').write_text(json.dumps(audit,indent=2))
print(json.dumps(audit,indent=2))
