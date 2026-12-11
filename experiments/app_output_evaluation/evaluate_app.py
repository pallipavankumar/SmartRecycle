"""Compare the unchanged app's real identification stage with public labels.

Never generates Blender code, alters app settings, or substitutes a trained model.
Run: python evaluate_app.py prepare | run --limit 4 | run | report
"""
from pathlib import Path
import sys
sys.dont_write_bytecode = True
import argparse
import base64
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
import time
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[1]
BASELINE = PROJECT/'experiments/waste_recognition'
sys.path.insert(0,str(PROJECT))
MAPPING = {'cardboard':'Paper','paper':'Paper','plastic':'Plastic','metal':'Metal','glass':'Glass'}
CLASSES = ['Paper','Plastic','Metal','Glass']

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def save(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_suffix('.tmp')
    temporary.write_text(json.dumps(value,indent=2,ensure_ascii=False),encoding='utf8')
    temporary.replace(path)

def app_check():
    snapshot=json.loads((BASELINE/'app_snapshot.json').read_text())
    changed=[p for p,h in snapshot.items() if not (PROJECT/p).exists() or sha(PROJECT/p)!=h]
    if changed:raise RuntimeError('App differs from preserved snapshot: '+', '.join(changed))
    return len(snapshot)

def prepare():
    ROOT.mkdir(parents=True,exist_ok=True)
    if (ROOT/'protocol.json').exists():
        print('Frozen protocol already exists; it was not overwritten.',flush=True)
        return
    app_check()
    with (BASELINE/'data/manifest.csv').open(newline='') as stream:
        rows=[r for r in csv.DictReader(stream) if r['split']=='test']
    assert len(rows)==378
    # Interleave labels in a fixed order. Image selection never uses predictions.
    buckets={c:sorted([r for r in rows if r['class']==c],key=lambda r:hashlib.sha256(('20261026/'+r['path']).encode()).hexdigest())
             for c in ['cardboard','glass','metal','paper','plastic','trash']}
    ordered=[]
    while any(buckets.values()):
        for bucket in buckets.values():
            if bucket:ordered.append(bucket.pop(0))
    cohort=[{'id':f'image_{i+1:03d}','path':r['path'],'sha256':r['sha256'],
             'source_label':r['class'],'expected_app_category':MAPPING.get(r['class']),
             'group_id':r['group_id']} for i,r in enumerate(ordered)]
    save(ROOT/'cohort.json',cohort)
    from backend import settings
    protocol={'created_at':datetime.now(timezone.utc).isoformat(),'n_images':378,'n_category_scorable':357,
        'source_manifest_sha256':sha(BASELINE/'data/manifest.csv'),'cohort_sha256':sha(ROOT/'cohort.json'),
        'app_snapshot_sha256':sha(BASELINE/'app_snapshot.json'),'app_files_verified':94,
        'mapping':MAPPING,'unmapped_label':'trash','classes_scored':CLASSES,
        'provider_order':list(settings.PROVIDER_ORDER),
        'vision_models':{p:settings.PROVIDERS[p]['vision'] for p in settings.PROVIDER_ORDER if p in settings.PROVIDERS},
        'endpoint_stage':'Existing backend identification functions, before Blender; no UI or generation-success claim',
        'inputs':'Single image only; empty objectHint and municipality; confirmedElectronics false; no labels or filenames sent',
        'sample_policy':'All 378 held-out TrashNet images; labels and cohort frozen before any API prediction',
        'scoring':'Exact final app category against mapped author label on 357 mappable images; Unknown/other category are incorrect in overall scorable accuracy. Report accepted coverage and conditional accuracy separately. Service errors retained separately and in an all-request success metric.',
        'trash_policy':'All 21 trash images are sent and recorded, but not assigned an invented app truth category; excluded from category accuracy.',
        'scope':'Four app material categories only. No ground truth for product name, electronics, organic, composites, biodegradability or 3D fidelity.',
        'retries':'Existing provider fallback only. No per-image retry or dropping failures to improve scores. A service outage stops the batch; unattempted images stay pending.'}
    save(ROOT/'protocol.json',protocol)
    print('Frozen cohort: 378 images, 357 mappable labels, 21 trash diagnostic-only.',flush=True)

def records():
    return [json.loads(p.read_text(encoding='utf8')) for p in sorted((ROOT/'responses').glob('*.json'))]

def report():
    from sklearn.metrics import accuracy_score,balanced_accuracy_score,classification_report,confusion_matrix,f1_score
    cohort=json.loads((ROOT/'cohort.json').read_text())
    observed=records()
    scorable=[r for r in observed if r['expected_app_category'] is not None]
    valid=[r for r in scorable if r['status']=='ok']
    accepted=[r for r in valid if r['analysis']['category']!='Unknown' and not r['analysis']['needs_another_view']]
    def correct(r):return r['status']=='ok' and r['analysis']['category']==r['expected_app_category']
    categories=CLASSES+['Organic','E-Waste','Composite','Unknown']
    y=[r['expected_app_category'] for r in valid]
    p=[r['analysis']['category'] for r in valid]
    summary={'complete':len(observed)==len(cohort),'attempted':len(observed),'planned':len(cohort),'pending':len(cohort)-len(observed),
        'all_service_errors':sum(r['status']!='ok' for r in observed),'scorable_attempted':len(scorable),'scorable_valid_responses':len(valid),
        'scorable_correct':sum(correct(r) for r in scorable),'scorable_service_errors':sum(r['status']!='ok' for r in scorable),
        'all_request_correct_fraction':sum(correct(r) for r in scorable)/len(scorable) if scorable else None,
        'category_accuracy_valid_responses':accuracy_score(y,p) if valid else None,
        'macro_f1_four_ground_truth_categories':f1_score(y,p,labels=CLASSES,average='macro',zero_division=0) if valid else None,
        'accepted_coverage_among_valid':len(accepted)/len(valid) if valid else None,
        'accepted_only_category_accuracy':sum(correct(r) for r in accepted)/len(accepted) if accepted else None,
        'confusion_matrix_labels':categories,'confusion_matrix':confusion_matrix(y,p,labels=categories).tolist() if valid else [],
        'per_class':classification_report(y,p,labels=CLASSES,output_dict=True,zero_division=0) if valid else {},
        'diagnostic_only_trash_attempted':sum(r['source_label']=='trash' for r in observed),
        'app_files_verified_unchanged':app_check(),
        'interpretation':'Partial progress is not final accuracy. This measures backend identification, not full Android/Blender performance. Dataset labels are author annotations, not generated-model predictions.'}
    save(ROOT/'results.json',summary)
    fields=['id','path','source_label','expected_app_category','status','predicted_category','object_name','needs_another_view','provider_model','seconds']
    with (ROOT/'comparison.csv').open('w',newline='',encoding='utf8') as f:
        writer=csv.DictWriter(f,fields);writer.writeheader()
        for r in observed:
            a=r.get('analysis',{})
            writer.writerow({k:r.get(k,'') for k in fields if k not in ['predicted_category','object_name','needs_another_view']}|
                {'predicted_category':a.get('category',''),'object_name':a.get('object_name',''),'needs_another_view':a.get('needs_another_view','')})
    print(json.dumps({k:summary[k] for k in ['complete','attempted','planned','pending','all_service_errors','scorable_correct','scorable_valid_responses','category_accuracy_valid_responses']},indent=2),flush=True)

def run(limit,workers=1):
    from backend import settings
    from backend.server import ANALYSIS_PROMPT,Analysis,check_identification,decode_image
    from backend.schemas import ANALYSIS_SCHEMA
    from backend.ai_client import generate
    from backend.errors import GenerationError
    app_check()
    protocol=json.loads((ROOT/'protocol.json').read_text())
    assert sha(ROOT/'cohort.json')==protocol['cohort_sha256']
    assert list(settings.PROVIDER_ORDER)==protocol['provider_order']
    assert {p:settings.PROVIDERS[p]['vision'] for p in settings.PROVIDER_ORDER if p in settings.PROVIDERS}==protocol['vision_models']
    cohort=json.loads((ROOT/'cohort.json').read_text())
    done={r['id'] for r in records()}
    pending=[r for r in cohort if r['id'] not in done]
    if limit:pending=pending[:limit]
    def invoke(row):
        path=BASELINE/row['path'];assert sha(path)==row['sha256']
        image=decode_image('data:image/jpeg;base64,'+base64.b64encode(path.read_bytes()).decode())
        prompt=ANALYSIS_PROMPT+'\nUser hint: '+'\nMunicipality: '
        contents=[{'role':'user','content':[{'type':'input_text','text':prompt},
            {'type':'input_image','detail':'high','image_url':'data:image/jpeg;base64,'+base64.b64encode(image).decode()}]}]
        started=time.perf_counter();fallback=[];service_failure=False
        record={**row,'started_at':datetime.now(timezone.utc).isoformat(),'status':'error','provider_model':None}
        try:
            value,model=generate(contents,schema=ANALYSIS_SCHEMA,stage='vision',on_fallback=lambda p,r:fallback.append({'provider':p,'reason':r}))
            record['provider_model']=model;record['raw_analysis']=json.loads(value)
            analysis=check_identification(Analysis.model_validate_json(value),False)
            record.update(status='ok',analysis=analysis.model_dump())
        except GenerationError as error:
            record['error_type']=type(error).__name__;record['error']=str(error)
            service_failure='All configured AI providers are unavailable' in str(error) or 'Configure a Reka' in str(error)
        except Exception as error:
            record['error_type']=type(error).__name__
        record.update(seconds=round(time.perf_counter()-started,3),fallbacks=fallback,test_workers=workers)
        save(ROOT/'responses'/f"{row['id']}.json",record)
        print(f"{row['id']}: {record['status']}; predicted={record.get('analysis',{}).get('category','unavailable')}; provider={record['provider_model']}; {record['seconds']}s",flush=True)
        time.sleep(1)
        return service_failure
    iterator=iter(pending);stop=False
    with ThreadPoolExecutor(max_workers=workers) as pool:
        active={}
        for _ in range(workers):
            row=next(iterator,None)
            if row is not None:active[pool.submit(invoke,row)]=row['id']
        while active:
            finished,_=wait(active,return_when=FIRST_COMPLETED)
            for future in finished:
                active.pop(future)
                if future.result():stop=True
            if not stop:
                for _ in range(workers-len(active)):
                    row=next(iterator,None)
                    if row is not None:active[pool.submit(invoke,row)]=row['id']
        if stop:print('Provider outage: batch stopped; remaining images are pending, not counted as predictions.',flush=True)
    report()

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('command',choices=['prepare','run','report']);parser.add_argument('--limit',type=int,default=0);parser.add_argument('--workers',type=int,choices=[1,2],default=1)
    args=parser.parse_args()
    if args.command=='prepare':prepare()
    elif args.command=='run':run(args.limit,args.workers)
    else:report()
