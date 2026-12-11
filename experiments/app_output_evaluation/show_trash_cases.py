"""Show every diagnostic-only trash case without inventing ground-truth labels."""
from pathlib import Path
import csv
import json
import textwrap
from PIL import Image,ImageOps
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent
BASE=ROOT.parents[1]/'experiments/waste_recognition'
rows=[json.loads(p.read_text(encoding='utf8')) for p in sorted((ROOT/'responses').glob('*.json'))]
rows=[r for r in rows if r['source_label']=='trash']
assert len(rows)==21 and all(r['expected_app_category'] is None for r in rows)
fields=['id','source_file','dataset_label','app_predicted_name','app_predicted_category','status']
with (ROOT/'trash_diagnostics.csv').open('w',newline='',encoding='utf8') as stream:
    writer=csv.DictWriter(stream,fields);writer.writeheader()
    for r in rows:
        a=r.get('analysis',{})
        writer.writerow({'id':r['id'],'source_file':Path(r['path']).name,'dataset_label':'trash',
            'app_predicted_name':a.get('object_name',''),'app_predicted_category':a.get('category',''),'status':r['status']})
fig,axes=plt.subplots(6,4,figsize=(12,16),layout='constrained')
for ax,r in zip(axes.flat,rows):
    with Image.open(BASE/r['path']) as image:ax.imshow(ImageOps.exif_transpose(image).convert('RGB'))
    a=r.get('analysis',{})
    title=f"{r['id']} | {Path(r['path']).name}\nApp predicts: {a.get('category','unavailable')}\n"+textwrap.fill(a.get('object_name','No valid answer'),34)
    ax.set_title(title,fontsize=8,color='#514735');ax.axis('off')
for ax in list(axes.flat)[len(rows):]:ax.axis('off')
fig.suptitle("All 21 test images labeled 'trash' by TrashNet\nEvery image was tested. App names/categories below are predictions, not independently verified truth.",fontsize=12)
out=ROOT/'figures/trash_diagnostic_images.png'
fig.savefig(out,dpi=180,bbox_inches='tight',facecolor='white')
print(out)
