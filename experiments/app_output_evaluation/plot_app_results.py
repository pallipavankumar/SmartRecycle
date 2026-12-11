"""Publication plots from a COMPLETE app-versus-label evaluation only."""
from pathlib import Path
import json
import subprocess
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.metrics import confusion_matrix,classification_report

ROOT=Path(__file__).resolve().parent
result=json.loads((ROOT/'results.json').read_text())
if not result['complete']:
    raise SystemExit('Evaluation is incomplete. No final accuracy plots were generated.')
data=pd.read_csv(ROOT/'comparison.csv',keep_default_na=False)
scored=data[data.expected_app_category!=''].copy()
assert len(data)==378 and len(scored)==357
classes=['Paper','Plastic','Metal','Glass']
columns=classes+['Organic','E-Waste','Composite','Unknown','Service error']
scored['decision']=np.where(scored.status=='ok',scored.predicted_category,'Service error')
matrix=confusion_matrix(scored.expected_app_category,scored.decision,labels=columns)[:4]
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'pdf.fonttype':42})
out=ROOT/'figures';out.mkdir(exist_ok=True)
fig,ax=plt.subplots(figsize=(7.1,3.2),layout='constrained')
proportion=matrix/matrix.sum(1,keepdims=True)
im=ax.imshow(proportion,cmap='Blues',vmin=0,vmax=1,aspect='auto')
for r in range(4):
    for c in range(len(columns)):
        ax.text(c,r,f'{matrix[r,c]}\n{100*proportion[r,c]:.1f}%',ha='center',va='center',fontsize=7,
                color='white' if proportion[r,c]>.55 else '#18313f')
ax.set_xticks(range(len(columns)),columns,rotation=35,ha='right')
ax.set_yticks(range(4),[f'{c} (n={matrix[i].sum()})' for i,c in enumerate(classes)])
ax.set_xlabel('Actual app identification output');ax.set_ylabel('Mapped dataset ground truth')
ax.set_title('App identification on all 357 mappable test images; failures retained')
fig.colorbar(im,ax=ax,fraction=.025,pad=.02,label='Within-class fraction')
for suffix in ['png','pdf']:fig.savefig(out/f'app_confusion_matrix.{suffix}',dpi=300,bbox_inches='tight')
plt.close(fig)
pd.DataFrame(matrix,index=classes,columns=columns).to_csv(ROOT/'confusion_matrix.csv',index_label='mapped_truth')

report=classification_report(scored.expected_app_category,scored.decision,labels=classes,output_dict=True,zero_division=0)
table=pd.DataFrame([{'class':c,**report[c]} for c in classes]);table.to_csv(ROOT/'per_class_all_requests.csv',index=False)
fig,ax=plt.subplots(figsize=(3.6,3.3),layout='constrained')
y=np.arange(4)
for i,(metric,color) in enumerate([('precision','#24604a'),('recall','#417da0'),('f1-score','#c38332')]):
    ax.barh(y+(i-1)*.23,[report[c][metric] for c in classes],height=.21,label=metric.replace('-score','').capitalize(),color=color)
ax.set_yticks(y,classes);ax.invert_yaxis();ax.set_xlim(0,1.05);ax.set_xlabel('All-request score')
ax.legend(frameon=False,loc='upper center',bbox_to_anchor=(.5,-.25),ncol=3,columnspacing=1,handlelength=1.2)
ax.set_title('App category recognition\nService errors retained')
for suffix in ['png','pdf']:fig.savefig(out/f'app_per_class_metrics.{suffix}',dpi=300,bbox_inches='tight')
plt.close(fig)

# Conditional intervals describe this author-labeled dataset, not phone scenes.
rows=[json.loads(p.read_text(encoding='utf8')) for p in sorted((ROOT/'responses').glob('*.json'))]
rows=[r for r in rows if r['expected_app_category'] is not None]
groups={}
for r in rows:groups.setdefault(r['group_id'],[]).append(r)
values=list(groups.values());rng=np.random.default_rng(20261026);bootstrap=[]
for _ in range(2000):
    sample=[r for i in rng.integers(len(values),size=len(values)) for r in values[i]]
    bootstrap.append(sum(r['status']=='ok' and r['analysis']['category']==r['expected_app_category'] for r in sample)/len(sample))
ci=np.percentile(bootstrap,[2.5,97.5]).tolist()
summary={'all_request_accuracy_95_percentile_group_bootstrap_interval':ci,'replicates':2000,'seed':20261026,
    'macro_f1_all_requests':report['macro avg']['f1-score'],'service_errors_retained':True,
    'note':'One run of the deployed provider mixture; not a training-seed experiment or app camera/Blender evaluation.'}
(ROOT/'uncertainty.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))
subprocess.run([sys.executable,str(ROOT/'finish_report.py')],check=True)
