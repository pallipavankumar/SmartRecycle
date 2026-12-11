"""Create a standalone evidence report from saved measurements, with no API calls."""
from pathlib import Path
from collections import Counter
from datetime import date
from html import escape
import hashlib
import json

import matplotlib
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT,TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle,getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,PageBreak,KeepTogether
from PIL import Image as PILImage

ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parents[1]
MODEL=PROJECT/'experiments/waste_recognition'
OUT=PROJECT/'output/pdf/The_Recycle_App_Metrics_Dataset_and_Outputs.pdf'
OUT.parent.mkdir(exist_ok=True,parents=True)
load=lambda p:json.loads(p.read_text(encoding='utf8'))
data=load(MODEL/'data/summary.json');protocol=load(MODEL/'protocol.json')
trained=load(MODEL/'runs/test_evaluation.json');env=load(MODEL/'runs/environment.json')
app=load(ROOT/'results.json');unc=load(ROOT/'uncertainty.json');audit=load(ROOT/'evidence_audit.json')
model_audit=load(MODEL/'evidence_verification.json')
assert app['complete'] and app['attempted']==378 and audit['app_files_verified_unchanged']==94
assert model_audit['app_files_verified_unchanged']==94
primary=trained['models']['mobilenet_seed_2026'];app_class=pd.read_csv(ROOT/'per_class_all_requests.csv')
rows=[load(p) for p in sorted((ROOT/'responses').glob('*.json'))]
scored=[r for r in rows if r['expected_app_category'] is not None]
assert len(rows)==378 and len(scored)==357
assert sum(r['status']=='ok' and r['analysis']['category']==r['expected_app_category'] for r in scored)==314
pct=lambda x:f'{100*x:.2f}%'
f3=lambda x:f'{x:.3f}'

fontdir=Path(matplotlib.get_data_path())/'fonts/ttf'
for name,file in [('Body','DejaVuSans.ttf'),('Bold','DejaVuSans-Bold.ttf'),('Italic','DejaVuSans-Oblique.ttf'),('Mono','DejaVuSansMono.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(fontdir/file)))
pdfmetrics.registerFontFamily('Body',normal='Body',bold='Bold',italic='Italic',boldItalic='Bold')
green=colors.HexColor('#205946');ink=colors.HexColor('#172D35');muted=colors.HexColor('#52656A')
pale=colors.HexColor('#EEF5F1');line=colors.HexColor('#D6E1DB');gold=colors.HexColor('#F7F0E2')
styles={
    'title':ParagraphStyle('title',fontName='Bold',fontSize=27,leading=32,textColor=ink,spaceAfter=14),
    'h1':ParagraphStyle('h1',fontName='Bold',fontSize=19,leading=23,textColor=ink,spaceAfter=10),
    'h2':ParagraphStyle('h2',fontName='Bold',fontSize=11.5,leading=15,textColor=green,spaceBefore=8,spaceAfter=6),
    'body':ParagraphStyle('body',fontName='Body',fontSize=9.5,leading=13.4,textColor=ink,spaceAfter=8),
    'small':ParagraphStyle('small',fontName='Body',fontSize=8,leading=11,textColor=muted,spaceAfter=6),
    'table':ParagraphStyle('table',fontName='Body',fontSize=8.5,leading=11.4,textColor=ink),
    'thead':ParagraphStyle('thead',fontName='Bold',fontSize=8.5,leading=11.4,textColor=colors.white),
    'tiny':ParagraphStyle('tiny',fontName='Body',fontSize=7.5,leading=10,textColor=muted),
    'mono':ParagraphStyle('mono',fontName='Mono',fontSize=7,leading=10,textColor=muted,spaceAfter=6),
    'metric':ParagraphStyle('metric',fontName='Bold',fontSize=28,leading=32,textColor=green),
}
W=A4[0]-84;story=[]
def P(text,kind='body'):
    return Paragraph(text,styles[kind])
def para(text,kind='body'):
    story.append(P(text,kind))
def title(number,text,sub=None):
    para(f'{number:02d} / EVALUATION RECORD','small');para(text,'h1')
    if sub:para(sub)
def table(headers,body,widths=None,small=False):
    converted=[[P(escape(str(c)),'thead') for c in headers]]
    converted += [[P(escape(str(c)),'tiny' if small else 'table') for c in row] for row in body]
    t=Table(converted,colWidths=widths or [W/len(headers)]*len(headers),repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),green),('VALIGN',(0,0),(-1,-1),'TOP'),
        ('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),
        ('TOPPADDING',(0,0),(-1,-1),5 if not small else 4),('BOTTOMPADDING',(0,0),(-1,-1),5 if not small else 4),
        ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F5F8F6')]),
        ('LINEBELOW',(0,0),(-1,0),.7,green),('LINEBELOW',(0,-1),(-1,-1),.7,line)]))
    story.extend([t,Spacer(1,8)])
def note(text,bg=pale):
    t=Table([[P(text,'body')]],colWidths=[W]);t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),bg),
        ('BOX',(0,0),(-1,-1),.5,line),('LEFTPADDING',(0,0),(-1,-1),10),('RIGHTPADDING',(0,0),(-1,-1),10),
        ('TOPPADDING',(0,0),(-1,-1),9),('BOTTOMPADDING',(0,0),(-1,-1),3)]))
    story.extend([t,Spacer(1,9)])
def figure(path,maxw=W,maxh=230,caption=None):
    with PILImage.open(path) as im:w,h=im.size
    scale=min(maxw/w,maxh/h);item=Image(str(path),w*scale,h*scale);item.hAlign='CENTER'
    parts=[item]
    if caption:parts.append(P(caption,'small'))
    parts.append(Spacer(1,5))
    story.append(KeepTogether(parts))
def newpage():story.append(PageBreak())
def footer(canvas,doc):
    canvas.saveState();pw,ph=A4
    canvas.setStrokeColor(line);canvas.line(42,ph-43,pw-42,ph-43)
    canvas.setFont('Bold',8);canvas.setFillColor(green);canvas.drawString(42,ph-31,'THE RECYCLE APP')
    canvas.setFont('Body',8);canvas.setFillColor(muted);canvas.drawRightString(pw-42,ph-31,'DATASET / TRAINING / MEASURED OUTPUTS')
    canvas.setStrokeColor(line);canvas.line(42,36,pw-42,36)
    canvas.setFont('Body',7.5);canvas.drawString(42,23,'Prepared 27 October 2026 | Results read from saved experiment evidence')
    canvas.drawRightString(pw-42,23,f'{doc.page}')
    canvas.restoreState()

# 1. A plain-language overview prevents the two scores being confused.
para('RESEARCH EVIDENCE REPORT','small')
para('Dataset, training<br/>and evaluation outputs','title')
para('<b>The Recycle App / SmartRecycle AR</b><br/>Palli Pavan Kumar, Gilledi Santhosh and Salva Soumya<br/>Faculty: Niha K | Prepared 27 October 2026')
note('<b>Two experiments, two different questions.</b> We trained a separate material classifier and also tested the app\'s existing AI identification stage. The trained classifier is not installed in the app. Its score must not be described as the app\'s accuracy.')
cards=[]
for label,value,detail in [('TRAINED CLASSIFIER',pct(primary['accuracy']),'348 of 378 test images; six source labels'),('EXISTING APP',pct(app['all_request_correct_fraction']),'314 of 357 mapped requests; failures retained')]:
    cards.append([P(label,'small'),P(value,'metric'),P(detail,'small')])
card_tables=[]
for c in cards:
    t=Table([[x] for x in c],colWidths=[(W-12)/2]);t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),pale),('LEFTPADDING',(0,0),(-1,-1),12),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),5)]));card_tables.append(t)
story.append(Table([[card_tables[0],'',card_tables[1]]],colWidths=[(W-12)/2,12,(W-12)/2],style=TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),0),('RIGHTPADDING',(0,0),(-1,-1),0)])))
story.append(Spacer(1,14))
table(['Question','Experiment and output'],[
    ['What was trained?','MobileNetV3-Small with ImageNet initialization, then six-class TrashNet training and fine-tuning.'],
    ['What was tested in the app?','Its unchanged image-analysis prompt, configured provider fallback, response validation and identity-evidence gate.'],
    ['What is the reference?','Author-supplied dataset labels, frozen before requests. Correct labels and filenames were not sent to the app.'],
    ['What is not established?','Exact product identity, all eight app categories, live phone-camera generalization, biodegradability correctness, 3D fidelity or learning gains.']],[118,W-118])
para('Both experiments use the same 378-image public test cohort, but their label tasks differ. Their percentages are not a like-for-like ranking. The application source, configuration and Android package were not changed by the experiments.','small')
para('Reading guide','h2')
table(['Pages','What you can check'],[
    ['2-3','Exact dataset counts, source revision, duplicate handling and training setup.'],
    ['4-5','Trained-model metrics, all three seeds, confusion matrix and real test outputs.'],
    ['6-7','App metrics and input-versus-output comparisons.'],
],[65,W-65],small=True)

# 2. Exact dataset counts and source provenance.
newpage();title(2,'Dataset details','TrashNet supplies six image-level labels: cardboard, glass, metal, paper, plastic and trash. Most images show objects against a simple background.')
exclusions=Counter(r['class'] for r in load(MODEL/'data/exclusions.json'))
body=[]
for c in data['classes']:
    tr,va,te=[data['split_counts'][s][c] for s in ['train','validation','test']];retained=tr+va+te
    body.append([c.capitalize(),retained+exclusions[c],retained,tr,va,te])
body.append(['TOTAL',2527,2521,1764,379,378])
table(['Class','Source','Retained','Train','Validation','Test'],body,[111,74,81,70,95,80])
figure(MODEL/'figures/dataset_split.png',maxh=205,caption='Figure 1. Frozen training, validation and test counts. Trash is the smallest class.')
para('Audit and splitting','h2')
para('Six files in three identical-pixel pairs have conflicting labels; all six were excluded as ambiguous before training. Twenty near-image pairs were grouped using pHash distance &lt;= 4 and dHash distance &lt;= 6. A fixed 20-fold stratified group assignment (seed 2026) assigns folds 0-2 to test, 3-5 to validation and 6-19 to training. Paths, decoded pixels and identified hash groups do not overlap across splits. Physical-object IDs are absent, so physical-object disjointness is not established.')
para('Source: <link href="https://github.com/garythung/trashnet" color="#205946">github.com/garythung/trashnet</link> | Author repository license: MIT. Cite M. Yang and G. Thung, <i>Classification of trash for recyclability status</i>, Stanford CS229 project report, 2016.','small')
para('Pinned revision: '+data['revision'],'mono')
para('Archive SHA256:<br/>'+data['archive_sha256'][:32]+'<br/>'+data['archive_sha256'][32:],'mono')

# 3. Reproducible training parameters, not generic descriptions.
newpage();title(3,'Model training setup','The trained model is a research baseline alongside the app. Transfer learning starts from official ImageNet weights; it is not training from random initialization.')
table(['Setting','Recorded value'],[
    ['Architecture / head','TorchVision MobileNetV3-Small; replace output layer with six class outputs.'],
    ['Runs / checkpoint rule','Seeds 2026 (predeclared primary), 42 and 7. Select maximum validation macro F1; ties use lower validation cross-entropy.'],
    ['Epochs / batch / optimizer','Maximum 18 epochs, batch 32, AdamW, weight decay 0.0001. All runs completed 18 epochs.'],
    ['Training phases','First 3 epochs: backbone frozen. Remaining epochs: full fine-tuning. Head LR 0.001; backbone LR 0.0003; cosine fine-tuning schedule.'],
    ['Loss / stopping','Training-frequency-weighted cross-entropy. Stop after 6 non-improving fine-tuning epochs; test data never chooses checkpoints.'],
    ['Transforms','Training-only random crop to 224, flip, rotation up to 15 degrees and mild color jitter. Validation/test: resize 256, center crop 224, ImageNet normalization.'],
    ['Observed environment',f"{env['gpu']}; CUDA {env['cuda']}; Python {env['python']}; PyTorch {env['torch']}; TorchVision {env['torchvision']}."]],[119,W-119],small=True)
figure(MODEL/'figures/learning_curves.png',maxw=315,maxh=330,caption='Figure 2. Validation macro F1 for all seeds and unweighted train/validation loss for the primary run. Stars mark selected epochs; the dotted line separates training phases. Loss curves use unweighted cross-entropy for comparability, although gradients use class weights.')
para('Actual trained checkpoint files are retained under runs/seed_2026, runs/seed_42 and runs/seed_7. The model is not connected to the Android app.','small')

# 4. Trained model measurements, all seeds and comparators.
newpage();title(4,'Trained model: measured results','Primary run: seed 2026, selected at epoch 13 by validation macro F1. All metrics below use the 378-image six-label test set.')
table(['Primary test metric','Value','Primary test metric','Value'],[
    ['Accuracy',pct(primary['accuracy']),'Correct / tested','348 / 378'],
    ['Macro F1',f3(primary['macro_f1']),'Weighted F1',f3(primary['weighted_f1'])],
    ['Balanced accuracy',pct(primary['balanced_accuracy']),'Matthews coefficient',f3(primary['mcc'])],
    ['Accuracy 95% interval','89.15%-94.93%','Macro F1 95% interval','0.863-0.938']],[155,100,155,101])
seed_rows=[]
for seed in protocol['training_seeds']:
    r=trained['models'][f'mobilenet_seed_{seed}'];complete=load(MODEL/f'runs/seed_{seed}/training_complete.json')
    seed_rows.append([seed,complete['selected_epoch'],pct(r['accuracy']),f3(r['macro_f1'])])
table(['Training seed','Selected epoch','Test accuracy','Macro F1'],seed_rows,[128,128,128,127])
para(f"Mean over three runs: <b>{pct(trained['seed_summary']['accuracy']['mean'])} +/- {100*trained['seed_summary']['accuracy']['sample_sd']:.2f} percentage points</b>; macro F1 {trained['seed_summary']['macro_f1']['mean']:.3f} +/- {trained['seed_summary']['macro_f1']['sample_sd']:.3f}. The same test set is reused; this is training variation, not three independent datasets. Frozen-feature logistic regression: {pct(trained['models']['frozen_feature_logistic']['accuracy'])}; training-majority predictor: {pct(trained['models']['train_majority']['accuracy'])}.",'small')
table(['Class','Test n','Precision','Recall','F1'],[[c.capitalize(),int(primary['classification_report'][c]['support']),pct(primary['classification_report'][c]['precision']),pct(primary['classification_report'][c]['recall']),f3(primary['classification_report'][c]['f1-score'])] for c in data['classes']],[115,65,110,110,111],small=True)
figure(MODEL/'figures/confusion_matrix.png',maxw=310,maxh=197,caption='Figure 3. Trained-model confusion matrix. Counts and percentages describe dataset-label agreement. Trash has the lowest class F1; glass predicted as plastic is the most frequent cross-class error.')

# 5. Actual held-out model outputs, including mistakes.
newpage();title(5,'Trained model: output examples','These are actual saved predictions on held-out test images. The first six panels show one correct case per class; the next six show the first errors by file path. Selection is deterministic.')
figure(MODEL/'figures/held_out_examples.png',maxh=435,caption='Figure 4. Dataset labels, predicted labels and softmax scores from the primary MobileNet run. Both successes and errors are retained.')
note('<b>Read the scores correctly.</b> A softmax score is a model output, not a calibrated probability that an answer is correct. A six-class classifier can still assign a material label to an out-of-scope item or an empty frame.')
para('What the model outputs','h2')
para('One of the six source labels plus six softmax scores. The saved checkpoint can be used through the research-only predict.py command. It does not generate a Blender script or a GLB. The app\'s existing pipeline handles those stages separately.')
para('What this result supports','h2')
para('The evidence supports six-class material classification under the recorded public-data protocol. It does not prove exact brand/product identification, electronics recognition, student learning or 3D reconstruction accuracy. Public images and simple backgrounds differ from real student camera scenes.')

# 6. Actual app measurements, with every denominator explicit.
newpage();title(6,'Existing app: measured results','The app identification stage is tested using its existing image decoding, prompt, schema, provider fallbacks and identity-evidence gate. No labels, filenames, hints or user confirmations are supplied to the AI.')
table(['Measure','Result','Denominator / scope'],[
    ['Entire cohort','378 requests','368 valid analyses; 10 provider failures'],
    ['Mapped material requests','357','Cardboard + paper -> Paper; Plastic, Metal, Glass map directly'],
    ['All-request agreement',pct(app['all_request_correct_fraction']),'314 / 357; API failures retained'],
    ['Valid-response agreement',pct(app['category_accuracy_valid_responses']),'314 / 347 valid mapped responses'],
    ['Macro precision / recall','97.35% / 89.13%','Four reference classes; failures retained'],
    ['Macro F1 / weighted F1','0.930 / 0.926','Four reference classes; failures retained'],
    ['Agreement 95% interval','84.49%-91.29%','2,000 test-group bootstrap resamples'],
    ['Clear-answer subset','91.64% coverage; 95.28% agreement','318 / 347 valid; 303 / 318 match. Not the primary result.']],[142,127,W-269],small=True)
table(['Mapped class','Test n','Precision','Recall','F1'],[[r['class'],int(r['support']),pct(r['precision']),pct(r['recall']),f3(r['f1-score'])] for _,r in app_class.iterrows()],[115,65,110,110,111],small=True)
figure(ROOT/'figures/app_confusion_matrix.png',maxh=230,caption='Figure 5. App outcomes on all 357 mapped requests. Unknown outputs, other categories and API failures are visible rather than dropped.')
para('A clear answer means a valid category other than Unknown with needs_another_view=false. That subset covers 89.08% of all mapped requests. Its conditional score must be shown with coverage, not substituted for the overall result. The test stops before Blender; it does not measure full Android scan-to-GLB completion.','small')

# 7. Show app output versus the reference on exactly the same images.
newpage();title(7,'Existing app: input versus output','The first six frozen cases pair the actual input images with the author labels and saved app predictions. They were not chosen because their answers were favorable.')
figure(ROOT/'figures/first_six_app_comparisons.png',maxh=365,caption='Figure 6. Actual app identification outputs. The label above each photograph shows the author category, the fixed mapping and the app answer. A mismatch can reflect different category definitions, not only an incorrect material judgment.')
table(['Outcome on mapped requests','Count','Interpretation'],[
    ['Reference category matched',314,'Correct under the fixed material-label mapping'],
    ['Different mapped material',7,'For example, Plastic instead of Glass'],
    ['Composite predicted',14,'May reflect coatings or bonded layers absent from source labels'],
    ['Unknown predicted',12,'Retained uncertain identification'],
    ['Provider failure',10,'No usable analysis; retained in all-request agreement'],
    ['TOTAL',357,'All mapped requests accounted for']],[171,55,W-226],small=True)
para('Provider outputs','h2')
para('Valid analyses came from Groq qwen/qwen3.8-27b (30 responses) and Gemini gemini-3.5-flash-lite (338 responses). Reka returned no valid output in this run. Account rejection, quota/rate limits and 503 responses were logged. Early requests were serial; two brief two-worker batches were followed by serial execution and bounded outage backoff. These observations are not a controlled provider comparison or a single-user availability benchmark.','small')


doc=SimpleDocTemplate(str(OUT),pagesize=A4,rightMargin=42,leftMargin=42,topMargin=64,bottomMargin=48,
    title='The Recycle App: Metrics, Dataset, Training and Outputs',author='SmartRecycle AR project team')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
evidence={'pdf':str(OUT),'sha256':hashlib.sha256(OUT.read_bytes()).hexdigest(),
    'source_files':{str(p.relative_to(PROJECT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [MODEL/'protocol.json',MODEL/'data/summary.json',MODEL/'runs/test_evaluation.json',ROOT/'results.json',ROOT/'evidence_audit.json']}}
(PROJECT/'output/research/Metrics_Dataset_Report_Provenance.json').write_text(json.dumps(evidence,indent=2))
print(OUT)
