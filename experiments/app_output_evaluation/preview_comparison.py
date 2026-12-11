"""Show the first six frozen cases with real app responses; no accuracy claim."""
from pathlib import Path
import json
import textwrap
from PIL import Image,ImageOps
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent
DATA=ROOT.parents[1]/'experiments/waste_recognition'
cohort=json.loads((ROOT/'cohort.json').read_text())[:6]
fig,axes=plt.subplots(2,3,figsize=(10,7.2),layout='constrained')
for ax,row in zip(axes.flat,cohort):
    response=ROOT/'responses'/f"{row['id']}.json"
    if not response.exists():
        ax.text(.5,.5,'Pending',ha='center');ax.axis('off');continue
    record=json.loads(response.read_text(encoding='utf8'));analysis=record.get('analysis',{})
    with Image.open(DATA/row['path']) as im:ax.imshow(ImageOps.exif_transpose(im).convert('RGB'))
    target=row['expected_app_category']
    color='#766438' if target is None else '#24604a' if analysis.get('category')==target else '#9b473d'
    heading=f"{row['id']} | Dataset: {row['source_label']}\nMapped label: {target or 'not scored'} | App: {analysis.get('category','service error')}"
    name=textwrap.fill(analysis.get('object_name','No object name returned'),40)
    ax.set_title(heading+'\n'+name,fontsize=9,color=color);ax.axis('off')
fig.suptitle('Same input images: author dataset labels versus unchanged app identification\nFirst six frozen cases; examples only, not a final accuracy estimate. Disagreement can reflect different category definitions.',fontsize=11)
out=ROOT/'figures';out.mkdir(exist_ok=True)
for suffix in ['png','pdf']:fig.savefig(out/f'first_six_app_comparisons.{suffix}',dpi=220,bbox_inches='tight')
print(out/'first_six_app_comparisons.png')
