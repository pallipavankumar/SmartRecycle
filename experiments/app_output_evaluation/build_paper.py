"""Build a NEW IEEE manuscript with actual-app evaluation as the primary result."""
from pathlib import Path
from collections import Counter
import hashlib
import json
import re
import shutil
import numpy as np
import pandas as pd
from PIL import Image,ImageOps
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.metrics import classification_report

ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parents[1]
BASE=PROJECT/'output/latex/SmartRecycle_IEEE_Updated'
OUT=PROJECT/'output/latex/SmartRecycle_IEEE_App_Evaluation'
OUT.mkdir(exist_ok=True);(OUT/'images').mkdir(exist_ok=True)
for p in (BASE/'images').glob('*'):shutil.copy2(p,OUT/'images'/p.name)
result=json.loads((ROOT/'results.json').read_text())
audit=json.loads((ROOT/'evidence_audit.json').read_text())
uncertainty=json.loads((ROOT/'uncertainty.json').read_text())
protocol=json.loads((ROOT/'protocol.json').read_text())
baseline_root=PROJECT/'experiments/waste_recognition'
baseline=json.loads((baseline_root/'runs/test_evaluation.json').read_text())
assert result['complete'] and result['attempted']==378 and audit['app_files_verified_unchanged']==94
records=[json.loads(p.read_text(encoding='utf8')) for p in sorted((ROOT/'responses').glob('*.json'))]
scored=[r for r in records if r['expected_app_category'] is not None]
truth=[r['expected_app_category'] for r in scored]
decisions=[r['analysis']['category'] if r['status']=='ok' else 'Service error' for r in scored]
classes=protocol['classes_scored']
stats=classification_report(truth,decisions,labels=classes,output_dict=True,zero_division=0)
counts=Counter(decisions)
models=Counter(r['provider_model'] for r in records if r['status']=='ok')
assert len(scored)==357 and sum(t==p for t,p in zip(truth,decisions))==314
assert sum(models.values())==368
qualifying=[r for r in scored if r['status']=='ok' and r['analysis']['category']!='Unknown' and not r['analysis']['needs_another_view']]
assert len(qualifying)==318
pc=lambda n:f'{100*n:.2f}'
ci=uncertainty['all_request_accuracy_95_percentile_group_bootstrap_interval']
macro=stats['macro avg'];weighted=stats['weighted avg']
paper_metrics={**result,'all_request_macro_precision':macro['precision'],'all_request_macro_recall':macro['recall'],
    'all_request_macro_f1':macro['f1-score'],'all_request_weighted_f1':weighted['f1-score'],
    'qualifying_responses':len(qualifying),'provider_models':dict(models),'uncertainty':uncertainty}
(OUT/'metrics.json').write_text(json.dumps(paper_metrics,indent=2))

plt.rcParams.update({'font.family':'DejaVu Sans','font.size':7,'pdf.fonttype':42,'ps.fonttype':42})
cols=classes+['Composite','Unknown','Service error']
matrix=np.array([[sum(t==c and p==d for t,p in zip(truth,decisions)) for d in cols] for c in classes])
assert matrix.sum()==357
prop=matrix/matrix.sum(1,keepdims=True)
fig,ax=plt.subplots(figsize=(3.6,2.65),layout='constrained')
im=ax.imshow(prop,cmap='Blues',vmin=0,vmax=1,aspect='auto')
for r in range(4):
    for c in range(7):ax.text(c,r,f'{matrix[r,c]}\n{100*prop[r,c]:.1f}%',ha='center',va='center',fontsize=6.4,color='white' if prop[r,c]>.55 else '#18313f')
ax.set_xticks(range(7),['Paper','Plastic','Metal','Glass','Composite','Unknown','API error'],rotation=40,ha='right',fontsize=6.5)
ax.set_yticks(range(4),classes,fontsize=7)
ax.set_xlabel('App output');ax.set_ylabel('Mapped dataset label')
fig.colorbar(im,ax=ax,fraction=.025,pad=.02)
fig.savefig(OUT/'images/app_confusion.pdf',bbox_inches='tight');plt.close(fig)

cohort=json.loads((ROOT/'cohort.json').read_text())
by_id={r['id']:r for r in records}
fig,axes=plt.subplots(3,2,figsize=(3.6,4.9),layout='constrained')
for i,(ax,row) in enumerate(zip(axes.flat,cohort[:6])):
    with Image.open(baseline_root/row['path']) as image:ax.imshow(ImageOps.exif_transpose(image).convert('RGB'))
    prediction=by_id[row['id']]['analysis']['category']
    expected=row['expected_app_category'] or 'not scored'
    ax.set_title(f"({chr(97+i)}) Dataset: {row['source_label']}\nExpected: {expected}; app: {prediction}",fontsize=6.6)
    ax.axis('off')
fig.savefig(OUT/'images/app_examples.pdf',bbox_inches='tight');plt.close(fig)
shutil.copy2(baseline_root/'figures/learning_curves.pdf',OUT/'images/baseline_learning.pdf')

text=(BASE/'main.tex').read_text(encoding='utf8')
old_entries=re.findall(r'\\bibitem\{([^}]+)\}(.*?)(?=\\bibitem|\\end\{thebibliography\})',text,re.S)
abstract=rf'''Students need explanations for waste categories as well as labels. SmartRecycle AR connects a photographed item to visible clues, waste-type guidance, reduce, reuse and recycle activities, and procedurally generated Blender geometry. This paper evaluates the existing identification stage against author-supplied public-dataset labels rather than treating software tests as recognition accuracy. A frozen cohort of 378 TrashNet images is processed using the app's unchanged prompts, provider fallback and evidence gate, without labels or hints in the requests. A predeclared mapping supports four material categories for 357 images; 21 heterogeneous trash images are retained for diagnostic analysis. The app matches 314 mapped labels, giving {pc(result['all_request_correct_fraction'])}\% agreement with failures retained and {pc(result['category_accuracy_valid_responses'])}\% among 347 valid responses. All-request macro F1 is {macro['f1-score']:.3f}; ten requests fail at the provider stage. A separate six-class MobileNetV3-Small transfer-learning experiment provides training evidence but is not installed in the app. Saved predictions, confusion matrices, class metrics and genuine phone examples document both successful and uncertain outcomes. Public-label taxonomy, unknown provider pretraining exposure and restricted category coverage limit interpretation. Exact product identity, biodegradability correctness, 3D fidelity, surface anchoring and learning gains remain unmeasured.'''
text=re.sub(r'\\begin\{abstract\}.*?\\end\{abstract\}',lambda _:r'\begin{abstract}\n'+abstract+'\n'+r'\end{abstract}',text,count=1,flags=re.S)
# Keep real newlines rather than an accidental literal LaTeX command.
text=text.replace(r'\begin{abstract}\n','\\begin{abstract}\n')
text=text.replace('Recognition accuracy, geometric resemblance and learning outcomes require separate studies.',
    'A fixed public-data experiment now measures the existing identification stage against mapped material labels. Phone-camera generalization, geometric resemblance and learning outcomes require further studies.')
text=text.replace('The paper reports three system-level contributions:','The paper reports four system-level contributions:')
needle=r'\item A section-based learning interface that links material categories with overlapping waste-type labels, the 3 Rs and practice, illustrated by saved objects from three different material categories.'
assert needle in text
text=text.replace(needle,needle+'\n'+r'\item A reproducible comparison of the unchanged app identification stage with frozen public-dataset labels, retaining abstentions and service failures and separating this evidence from an auxiliary trained classifier.')
text=text.replace('No physical calibration, recognition benchmark, frame-rate study or participant experiment was performed.',
    'These three development demonstrations are separate from the public-data recognition experiment below. No physical calibration, phone frame-rate study or participant experiment was performed.')
text=text.replace('the table explicitly identifies recognition accuracy, geometric fidelity and learning gains as unmeasured.',
    'the table distinguishes functional checks from recognition evidence. The direct identification test is reported separately below; geometric fidelity and learning gains remain unmeasured.')
text=text.replace('Recognition, fidelity and learning gains & Not measured & No accuracy or educational effect established',
    'Geometry fidelity and learning gains & Not measured & No reconstruction or educational effect established')

methods=r'''
\subsection{Direct App-Output Evaluation}\label{sec:app-protocol}
The primary recognition experiment, collected on 26--27 October 2026, executes the existing backend identification stage: image decoding, the unchanged analysis prompt and JSON schema, the configured provider fallback, response validation, and the evidence-based identity gate. Each request contains one image with no object hint, municipality or electronic-device confirmation. Neither the dataset label nor the filename is sent to the provider. The saved final category, rather than a separate classifier's prediction, is compared with the reference label. This tests the app's identification logic before Blender; it does not exercise Android camera framing, the full generation endpoint, GLB success or AR tracking. Hash checks verify that 94 fingerprinted app source and configuration files remain unchanged.

The cohort comes from TrashNet \cite{ref1}. An audit of 2,527 source files excludes six images in three identical-pixel pairs with conflicting labels. Among the remaining 2,521 images, a pair is grouped when its 64-bit perceptual-hash distance is at most four and difference-hash distance at most six; connected components prevent identified near duplicates from crossing partitions. A shuffled 20-fold stratified group assignment with seed 2026 allocates folds 0--2 to a 378-image test cohort, 3--5 to validation and 6--19 to training for the auxiliary classifier. The app is not trained on these partitions. The source revision, archive hash, split manifest and image hashes are retained. No physical-object identifiers are supplied, so hash separation does not establish object-disjointness.

The label mapping in Table~\ref{tab:app-mapping} is fixed before any app predictions are obtained. Cardboard and paper both map to the app's Paper category; glass, metal and plastic map directly. The heterogeneous trash label has no one-to-one counterpart among the app's material categories. All 21 trash images are processed and retained, but no expected app category is invented for them. The scored denominator is therefore 357, not 378. This choice is based on label compatibility, not on whether the app's answers are favorable.
\begin{table}[!htbp]
\caption{Dataset Label Mapping}\label{tab:app-mapping}
\centering\footnotesize\setlength{\tabcolsep}{3pt}\renewcommand{\arraystretch}{1.12}
\begin{tabularx}{\columnwidth}{@{}>{\raggedright\arraybackslash}X>{\raggedright\arraybackslash}Xr@{}}\toprule
\textbf{TrashNet label} & \textbf{Expected app category} & \textbf{Images}\\\midrule
Cardboard & Paper & 61\\
Paper & Paper & 89\\
Plastic & Plastic & 72\\
Metal & Metal & 60\\
Glass & Glass & 75\\
Trash & Diagnostic only & 21\\\midrule
Scored subset & Four material categories & 357\\
Entire cohort & All images attempted & 378\\\bottomrule
\end{tabularx}
\end{table}

An output of Unknown remains a non-match for a mapped label, while a service failure remains in the primary request denominator. Individual failed images are not rerun to seek a better answer. After an outage, only unattempted images resume. The first 50 outputs are collected serially; two brief two-worker batches encounter provider 503 responses, after which the remaining requests return to serial execution with bounded outage backoff. Every received output and failure is kept. Operational events and returned models are recorded, so the results describe a provider mixture rather than a controlled comparison of individual models or single-user availability.

\subsection{App Metrics and Reference Limitations}
Let $N=357$ be the mapped requests, $V$ the number with valid analysis, and $C$ the number matching the mapped label. The primary agreement is $A_{\mathrm{all}}=C/N$; response-only agreement is $A_{\mathrm{valid}}=C/V$. For each of the four reference classes, precision and recall determine F1:
\begin{equation}
F_{1,k}=\frac{2TP_k}{2TP_k+FP_k+FN_k},\qquad
F_{1,\mathrm{macro}}=\frac{1}{4}\sum_{k=1}^{4}F_{1,k}.
\end{equation}
Zero denominators yield zero. For all-request metrics, Unknown, unmatched categories and service errors contribute false negatives to the reference class; none is reassigned to a correct label. Macro precision, macro recall and support-weighted F1 are also reported. The confusion matrix includes non-reference outputs, rather than silently dropping them.

A clear-answer subset is defined as valid responses with category other than Unknown and \texttt{needs\_another\_view=false}. Its conditional agreement is reported together with coverage, not substituted for the primary result. This is an analysis flag, not a measured Blender-generation acceptance rate. A 95\% interval for all-request agreement uses 2,000 percentile bootstrap resamples of test hash groups with seed 20261026. The interval conditions on the cohort and grouping rule; it is not uncertainty over different schools, devices or provider versions.

The reference measures material-label agreement, not universally correct disposal. A lined carton can receive a single-material author label while the app assigns Composite. Such disagreements are retained without post-test relabeling. Trash is not equivalent to the app's Unknown: a residual item may have an identifiable material. Ground truth for biodegradability, local collection, exact product names, electronics, Organic and Composite is absent here. Most source images have simple backgrounds, and provider pretraining exposure to this public dataset is unknown. New, independently labeled phone captures are needed for stronger application claims.

\subsection{Separate Transfer-Learning Experiment}\label{sec:auxiliary}
To retain evidence of model training without replacing the app, an auxiliary MobileNetV3-Small \cite{mobilenetv3} is initialized from official ImageNet-1K weights and given six TrashNet outputs. The same audited manifest contains 1,764 training, 379 validation and 378 test images. The six source labels remain separate for this experiment. Training seeds 2026, 42 and 7 share the fixed split; seed 2026 is declared primary before testing. Each run allows 18 epochs: three with the backbone frozen, then full fine-tuning. AdamW uses head learning rate $10^{-3}$, backbone rate $3\times10^{-4}$, weight decay $10^{-4}$, batch size 32 and a cosine fine-tuning schedule. Training-frequency-weighted cross-entropy addresses imbalance. Training-only random crops to $224\times224$, flips, rotations up to $15^{\circ}$ and mild color jitter augment images; validation and test use resize-to-256, center crop and ImageNet normalization.

Checkpoints maximize validation macro F1, breaking ties by lower validation cross-entropy; six non-improving fine-tuning epochs stop a run. The frozen checkpoints are tested only after all runs finish. Fixed comparators are the training-majority class and balanced logistic regression with $C=1$ on standardized frozen ImageNet features fitted to training examples only. This classifier is never installed in the app. Its six-label task differs from the app's four-category mapping, so their scores are not a like-for-like ranking.
'''
anchor=r'\section{Results and Discussion}\label{sec:results}'
assert anchor in text;text=text.replace(anchor,methods+'\n'+anchor,1)

metric_rows=[
    ('Mapped requests',str(len(scored)),'All mapped images'),
    ('Valid analyses',str(result['scorable_valid_responses']),'Service failures excluded'),
    ('Matching decisions',str(result['scorable_correct']),'Reference-label matches'),
    ('All-request agreement',pc(result['all_request_correct_fraction'])+r'\%',r'$314/357$'),
    ('Valid-response agreement',pc(result['category_accuracy_valid_responses'])+r'\%',r'$314/347$'),
    ('Macro precision',f"{macro['precision']:.3f}",'Four reference classes'),
    ('Macro recall',f"{macro['recall']:.3f}",'Four reference classes'),
    ('Macro F1',f"{macro['f1-score']:.3f}",'Failures retained'),
    ('Weighted F1',f"{weighted['f1-score']:.3f}",'Reference supports'),
    (r'95\% agreement interval',f"[{pc(ci[0])}, {pc(ci[1])}]"+r'\%', 'Group bootstrap'),
    ('Clear-answer coverage',pc(result['accepted_coverage_among_valid'])+r'\%',r'$318/347$ valid analyses'),
    ('Conditional agreement',pc(result['accepted_only_category_accuracy'])+r'\%',r'$303/318$ clear answers')]
metric_tex='\n'.join(' & '.join(row)+r'\\' for row in metric_rows)
class_tex='\n'.join(f"{c} & {int(stats[c]['support'])} & {pc(stats[c]['precision'])} & {pc(stats[c]['recall'])} & {pc(stats[c]['f1-score'])} "+r'\\' for c in classes)
successful_models='; '.join(f"{m.replace('_',r'\_')} ({n} responses)" for m,n in models.items())
app_results=rf'''
\subsection{{Actual App Identification Results}}\label{{sec:app-results}}
All 378 cohort images are attempted. The app returns 368 valid analyses and ten provider-stage failures. Within the 357 mapped requests, 347 receive valid analyses and 314 match the reference category. The primary all-request agreement is therefore {pc(result['all_request_correct_fraction'])}\%, including all ten failures; agreement among valid responses is {pc(result['category_accuracy_valid_responses'])}\%. Table~\ref{{tab:app-metrics}} gives the denominators, class-averaged measures and uncertainty. The all-request macro precision, recall and F1 are {macro['precision']:.3f}, {macro['recall']:.3f} and {macro['f1-score']:.3f}, respectively. The 95\% group-bootstrap interval for primary agreement is [{pc(ci[0])}, {pc(ci[1])}]\%. A high conditional score does not replace this failure-inclusive result.
\begin{{table}}[!htbp]
\caption{{App Evaluation Metrics}}\label{{tab:app-metrics}}
\centering\footnotesize\setlength{{\tabcolsep}}{{3pt}}\renewcommand{{\arraystretch}}{{1.12}}
\begin{{tabularx}}{{\columnwidth}}{{@{{}}>{{\raggedright\arraybackslash}}X>{{\raggedleft\arraybackslash}}p{{.23\columnwidth}}>{{\raggedright\arraybackslash}}p{{.31\columnwidth}}@{{}}}}\toprule
\textbf{{Metric}} & \textbf{{Value}} & \textbf{{Scope}}\\\midrule
{metric_tex}
\bottomrule\end{{tabularx}}
\end{{table}}

For the clear-answer subset defined in Section~\ref{{sec:evaluation}}, coverage is {pc(result['accepted_coverage_among_valid'])}\% of valid mapped analyses (318/347), and 303 of these 318 decisions match, giving conditional agreement {pc(result['accepted_only_category_accuracy'])}\%. Relative to all 357 requests, this subset covers {pc(318/357)}\%. These figures describe the saved category and further-view flag, not confidence calibration, full job completion or classroom benefit.

Class-level outcomes in Table~\ref{{tab:app-classes}} retain service failures in each class's support. Metal has the highest recall, {pc(stats['Metal']['recall'])}\%; Paper has the lowest, {pc(stats['Paper']['recall'])}\%. Paper precision is 1.000 because no other mapped reference class is predicted as Paper; this does not mean that every paper item is recognized. The confusion matrix in Fig.~\ref{{fig:app-confusion}} shows the missing distinctions: 314 matches, seven cross-material predictions, 14 Composite outputs, 12 Unknown outputs and ten API failures account for all 357 mapped requests. Organic and E-Waste receive zero predictions in this subset and are omitted only from the displayed zero columns; the complete matrix is retained in the evidence files.
\begin{{table}}[!htbp]
\caption{{App Class Metrics}}\label{{tab:app-classes}}
\centering\footnotesize\setlength{{\tabcolsep}}{{3pt}}\renewcommand{{\arraystretch}}{{1.12}}
\begin{{tabularx}}{{\columnwidth}}{{@{{}}>{{\raggedright\arraybackslash}}Xrrrr@{{}}}}\toprule
\textbf{{Class}} & \textbf{{n}} & \textbf{{P (\%)}} & \textbf{{R (\%)}} & \textbf{{F1 (\%)}}\\\midrule
{class_tex}
\bottomrule\end{{tabularx}}
\end{{table}}
\begin{{figure}}[!htbp]\centering
\includegraphics[width=\columnwidth]{{app_confusion.pdf}}
\caption{{App classification outcomes.}}\label{{fig:app-confusion}}
\end{{figure}}

The first six frozen cases in Fig.~\ref{{fig:app-examples}} connect the numeric evaluation to actual inputs and saved app outputs. The cardboard image in panel (a) maps to Paper in the dataset protocol but receives Composite from the app; the photo alone does not independently verify a coating. The glass, metal and paper examples in panels (b)--(d) match their mapped labels. The crushed plastic bottle in panel (e) receives Unknown, illustrating a retained non-answer rather than a forced material label. Panel (f) belongs to the author's trash class and receives Composite; it is displayed but not declared correct or incorrect. These cases were selected by frozen order, not by outcome, and show backend identification records paired with their input images.
\begin{{figure}}[!htbp]\centering
\includegraphics[width=\columnwidth]{{app_examples.pdf}}
\caption{{Dataset images and app outputs.}}\label{{fig:app-examples}}
\end{{figure}}

All 21 trash images also receive valid analyses. They include wrappers, used paper towels, cups and packaging, and are kept as diagnostic cases because a residual label does not establish one material category. Their original labels, predictions and images are retained in the full comparison sheet. Replacing the reference label with the app's own prediction would create circular validation. Scoring these cases in app terms needs a reviewer who applies the app's category definitions without seeing its outputs.

Valid analyses come from Groq (30 responses, \texttt{{qwen/qwen3.8-27b}}) and Gemini (338 responses, \texttt{{gemini-3.5-flash-lite}}). Reka returns no valid analysis in this cohort; access rejection, Groq quota/rate limits and Gemini 503 responses appear in the fallback records. These are observations from this run, not current service guarantees or a controlled per-provider accuracy comparison. All 378 raw/final records and input images are accounted for. A separate verification script reproduces the evidence gate, checks the cohort hashes and recomputes the reported metrics. It also verifies the 94 unchanged app files.

\subsection{{Auxiliary Training Results}}\label{{sec:aux-results}}
The separate six-class experiment in Section~\ref{{sec:auxiliary}} supplies training evidence, not the app's recognition score. Its primary run predicts 348/378 source labels correctly ({pc(baseline['models']['mobilenet_seed_2026']['accuracy'])}\%) with macro F1 {baseline['models']['mobilenet_seed_2026']['macro_f1']:.3f}. Across three seeds, mean accuracy is {pc(baseline['seed_summary']['accuracy']['mean'])}\% with sample standard deviation {pc(baseline['seed_summary']['accuracy']['sample_sd'])} percentage points; the same test images are reused for all seeds. The frozen-feature logistic baseline scores {pc(baseline['models']['frozen_feature_logistic']['accuracy'])}\%, and the training-majority predictor scores {pc(baseline['models']['train_majority']['accuracy'])}\%. These are within-protocol comparators; their six-label task and handling of trash differ from the app's mapped four-category task.

The learning curves in Fig.~\ref{{fig:aux-learning}} mark validation-selected checkpoints at epochs 13, 17 and 13 for seeds 2026, 42 and 7. The primary validation macro F1 is 0.880 at epoch 13. Loss curves use unweighted cross-entropy for comparability, although gradients use training-frequency weights. No test curve is used for stopping or model selection. The checkpoints, histories and predictions remain separate research artifacts; the deployed app continues to use its existing provider-backed identification.
\begin{{figure}}[!htbp]\centering
\includegraphics[width=.92\columnwidth]{{baseline_learning.pdf}}
\caption{{Auxiliary training curves.}}\label{{fig:aux-learning}}
\end{{figure}}
\FloatBarrier
'''
anchor=r'\subsection{Electronic Device: CMF Buds Charging Case}'
assert anchor in text;text=text.replace(anchor,app_results+'\n'+anchor,1)
limitations=r'''
The public-data evaluation adds specific validity limits. It tests backend category agreement before Blender, not full Android capture-to-GLB success. The four-category mapping merges paper and cardboard and leaves trash unscored by design. Coated packaging can conflict with the author's single-material label, and no independent relabeling was performed. Hash groups reduce detected duplicate leakage, but physical-object identities and provider pretraining exposure remain unknown. Simple backgrounds differ from student camera scenes. The provider mixture, operational restart and rate limits prevent causal comparisons among providers or claims about single-user service availability. The bootstrap interval covers this cohort and grouping rule only. Neither this experiment nor the auxiliary classifier validates electronics, biodegradability or arbitrary-object recognition.

'''
anchor='A broader study should use held-out objects with teacher-reviewed labels'
assert anchor in text;text=text.replace(anchor,limitations+anchor,1)
old='The next step is to measure recognition, geometric resemblance and learning with an independently reviewed object set and a classroom study.'
assert old in text
text=text.replace(old,rf'The direct app evaluation records 314/357 mapped-label matches ({pc(result["all_request_correct_fraction"])}\%) with failures retained, while an auxiliary trained classifier remains a separate experiment. The next step is independent phone-image evaluation across all app categories, followed by geometric and classroom studies.')
text=text.replace(r'\begin{thebibliography}{45}',r'\begin{thebibliography}{46}')
text=text.replace(r'\IEEEtriggeratref{30}',r'\IEEEtriggeratref{31}')
newref=r'''\bibitem{mobilenetv3}
A. Howard et al., ``Searching for MobileNetV3,'' in Proc. IEEE/CVF Int. Conf. Comput. Vis. (ICCV), 2019, pp. 1314--1324. [Online]. Available: \url{https://openaccess.thecvf.com/content_ICCV_2019/html/Howard_Searching_for_MobileNetV3_ICCV_2019_paper.html}
'''
text=text.replace(r'\end{thebibliography}',newref+'\n'+r'\end{thebibliography}')
assert len(re.findall(r'\\bibitem\{',text))==46
new_entries=dict(re.findall(r'\\bibitem\{([^}]+)\}(.*?)(?=\\bibitem|\\end\{thebibliography\})',text,re.S))
assert all(new_entries[k].strip()==v.strip() for k,v in old_entries)
for label in re.findall(r'\\label\{((?:fig|tab):[^}]+)\}',text):
    assert text.index(r'\ref{'+label+'}')<text.index(r'\label{'+label+'}'),label
(OUT/'main.tex').write_text(text,encoding='utf8')
(OUT/'README.md').write_text('''# IEEE paper with actual app evaluation

Compile main.tex with pdfLaTeX twice, Tectonic or Overleaf, preserving images/.
The main result is actual backend identification versus mapped public labels:
314/357 (87.96%) including failures, 314/347 (90.49%) among valid responses.
Macro F1 across four reference classes is 0.930 with failures retained.
All 378 images were attempted; 21 trash records are diagnostic only, by design.
The auxiliary MobileNet training experiment is explicitly separate from the app.
Original 45 literature records are preserved, plus one architecture citation.
Plots and tables are read from verified saved predictions, not invented values.
Prior papers, app sources, backend configuration and Android packages are unchanged.
No venue page limit was supplied; confirm the target conference's limit separately.
''',encoding='utf8')
print(OUT/'main.tex')
print(json.dumps({'app_macro_precision':macro['precision'],'app_macro_recall':macro['recall'],'app_macro_f1':macro['f1-score'],'weighted_f1':weighted['f1-score'],'provider_models':dict(models),'figures':len(re.findall(r'\\begin\{figure\}',text)),'tables':len(re.findall(r'\\begin\{table\}',text))},indent=2))
