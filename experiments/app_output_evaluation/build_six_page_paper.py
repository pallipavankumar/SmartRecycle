"""Condense the general IEEE paper; preserve measured results and references."""
from pathlib import Path
import json,re,shutil
import numpy as np
import pandas as pd
from PIL import Image,ImageOps
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent;PROJECT=ROOT.parents[1]
BASE=PROJECT/'output/latex/SmartRecycle_IEEE_Submission_Final'
OUT=PROJECT/'output/latex/SmartRecycle_IEEE_Six_Page';(OUT/'images').mkdir(exist_ok=True)
original=(BASE/'main.tex').read_text(encoding='utf8')
metrics=json.loads((BASE/'metrics.json').read_text());assert metrics['scorable_correct']==314
cohort=json.loads((ROOT/'cohort.json').read_text())
records=[json.loads(p.read_text(encoding='utf8')) for p in sorted((ROOT/'responses').glob('*.json'))]
by_id={r['id']:r for r in records};scored=[r for r in records if r['expected_app_category'] is not None]
classes=['Paper','Plastic','Metal','Glass'];cols=classes+['Composite','Unknown','Service error']
matrix=np.array([[sum(r['expected_app_category']==c and (r['analysis']['category'] if r['status']=='ok' else 'Service error')==p for r in scored) for p in cols] for c in classes])
assert matrix.sum()==357
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':7.5,'pdf.fonttype':42,'ps.fonttype':42})
prop=matrix/matrix.sum(1,keepdims=True)
fig,ax=plt.subplots(figsize=(3.5,1.95),layout='constrained')
im=ax.imshow(prop,cmap='Blues',vmin=0,vmax=1,aspect='auto')
for r in range(4):
    for c in range(7):ax.text(c,r,str(matrix[r,c]),ha='center',va='center',fontsize=8,color='white' if prop[r,c]>.55 else '#18313f')
ax.set_yticks(range(4),classes);ax.set_xticks(range(7),['Paper','Plastic','Metal','Glass','Composite','Unknown','API error'],rotation=35,ha='right',fontsize=7)
ax.set_xlabel('App output');ax.set_ylabel('Reference class')
fig.colorbar(im,ax=ax,fraction=.025,pad=.02,ticks=[0,.5,1])
fig.savefig(OUT/'images/app_outcomes.pdf',bbox_inches='tight');plt.close(fig)

fig,axes=plt.subplots(1,2,figsize=(3.5,1.28),layout='constrained')
for ax,row in zip(axes,cohort[:2]):
    with Image.open(PROJECT/'experiments/waste_recognition'/row['path']) as image:ax.imshow(ImageOps.exif_transpose(image).convert('RGB'))
    ax.set_title(f"Reference: {row['expected_app_category']}\nApp: {by_id[row['id']]['analysis']['category']}",fontsize=7)
    ax.axis('off')
fig.savefig(OUT/'images/label_examples.pdf',bbox_inches='tight');plt.close(fig)

model=PROJECT/'experiments/waste_recognition'
colors=['#24604a','#417da0','#c38332']
fig,axes=plt.subplots(2,1,figsize=(3.5,2.25),layout='constrained',sharex=True)
for idx,seed in enumerate([2026,42,7]):
    h=pd.read_csv(model/f'runs/seed_{seed}/history.csv');chosen=json.loads((model/f'runs/seed_{seed}/training_complete.json').read_text())['selected_epoch']
    axes[0].plot(h.epoch,h.validation_macro_f1,color=colors[idx],linewidth=1,label=str(seed))
    row=h[h.epoch==chosen].iloc[0];axes[0].scatter([chosen],[row.validation_macro_f1],marker='*',s=30,color=colors[idx],edgecolors='black',linewidths=.2)
h=pd.read_csv(model/'runs/seed_2026/history.csv')
axes[0].set(ylabel='Macro F1',ylim=(0,1));axes[0].legend(frameon=False,ncol=3,loc='lower right',fontsize=6.5)
axes[1].plot(h.epoch,h.train_loss,color=colors[0],label='Train');axes[1].plot(h.epoch,h.validation_loss,color=colors[1],label='Validation')
axes[1].set(xlabel='Epoch',ylabel='Unweighted CE');axes[1].legend(frameon=False,fontsize=6.5)
for ax in axes:ax.axvline(3.5,color='#777777',linestyle=':',linewidth=.6);ax.set_xticks([1,3,6,9,12,15,18]);ax.tick_params(labelsize=6.5)
fig.savefig(OUT/'images/training_curves.pdf',bbox_inches='tight');plt.close(fig)
for name in ['biodegradable-current.png','plastic-ar-current.png']:shutil.copy2(BASE/'images'/name,OUT/'images'/name)

preamble=original.split(r'\begin{document}',1)[0]
preamble=preamble.replace('SmartRecycle AR: Evidence-Aware Waste Classification and Procedural 3D Visualization for Recycling Education','SmartRecycle AR: Evidence-Aware Waste Classification and Procedural 3D Learning')
preamble=preamble.replace(r'\setlength{\textfloatsep}{10pt plus 2pt minus 2pt}',r'\setlength{\textfloatsep}{8pt plus 2pt minus 2pt}')
preamble=preamble.replace(r'\setlength{\floatsep}{9pt plus 2pt minus 2pt}',r'\setlength{\floatsep}{7pt plus 2pt minus 2pt}')
authors=original.split(r'\author{',1)[1].split(r'\maketitle',1)[0]
authors=authors.replace(r'Mtech Integrated CSE\\with Data Science (SCOPE)\\Vellore Institute of Technology\\Vellore, Tamil Nadu, 632014',r'Integrated M.Tech. CSE\\Vellore Institute of Technology\\Vellore, India')
bib=original.split(r'\begin{thebibliography}{46}',1)[1].split(r'\end{thebibliography}',1)[0]
body=r'''
\begin{document}
\title{SmartRecycle AR: Evidence-Aware Waste Classification and Procedural 3D Learning}
\author{@@AUTHORS@@
\maketitle
\begin{abstract}
SmartRecycle AR connects image-based waste explanations, waste-type guidance and newly generated 3D visualization in an Android learning application. Structured image analysis guides validated Blender Python, restricted execution and GLB export. A fixed evaluation processes 378 TrashNet images through the existing identification stage without labels or hints in the requests. A predeclared mapping supports four material categories for 357 images; 21 heterogeneous trash images remain diagnostic-only. The app matches 314 labels: 87.96\% agreement with service failures retained, 90.49\% among valid responses, and all-request macro F1 of 0.930. A separate six-class MobileNetV3-Small experiment obtains mean accuracy 91.98\% across three training seeds; it is not deployed in the app. Saved outputs, class metrics, learning curves and camera-overlay examples support reproducibility. The study measures public-label agreement, not exact product identity, biodegradability correctness, 3D fidelity, physical anchoring or educational gains.
\end{abstract}
\begin{IEEEkeywords}
waste-sorting education, image classification, biodegradability, procedural 3D modeling, Blender, Android.
\end{IEEEkeywords}

\section{Introduction}
Waste-sorting decisions depend on material, function, contamination and local collection rules. A photograph can suggest a material without establishing recyclability or suitable disposal. Powered devices, coated packaging and bonded layers further complicate a single-bin answer. Waste-recognition datasets provide a starting point \cite{ref1,ref2}, but a student-facing application should also explain evidence, uncertainty and practical actions.

SmartRecycle AR, displayed as \emph{The Recycle App}, links a captured image to a material explanation, overlapping waste-type properties, reduce, reuse and recycle guidance, practice, and a procedurally generated model. Its objective is learning through observation and interaction. It generates geometry for the photographed item instead of retrieving a predefined object asset. Offline guides and practice remain available without generation services.

The contributions are an evidence-aware identification-to-lesson workflow; a checked image-to-part-plan-to-Blender pipeline with stored GLBs; and a reproducible evaluation separating actual app outputs from an auxiliary trained classifier. The work reports system integration and measured behavior, without claiming a new recognition algorithm or improved learning outcomes.

\section{Literature Survey}
The project survey covers 45 publications. Waste-image classification and contextual litter detection establish distinct material-recognition and localization tasks \cite{ref1,ref2}. Visual hallucination research motivates keeping observed evidence separate from inferred identity \cite{ref28}. Reviews of educational AR describe adoption, learning and implementation conditions \cite{ref3,ref4,ref5,ref6,ref7,ref8,ref9}; AI-assisted AR frameworks motivate integrated feedback and interactive lessons \cite{ref10,ref11,ref12,ref13}.

Mixed-reality reading interfaces and multimodal educational assistants offer related interaction designs, but do not validate photographed waste classification \cite{ref24,ref25,ref26,ref27,ref31}. Sustainability and environmental-education reviews identify varied intervention designs and evaluation gaps \cite{ref14,ref15,ref16,ref17,ref36,ref37,ref40}. Classroom studies connect immersive activities with environmental or science learning under their own conditions \cite{ref18,ref19,ref20,ref21,ref22,ref34,ref35,ref41}. Recycling feedback, serious games and gamification inform practical learning activities \cite{ref32,ref33,ref23,ref38,ref39,ref42}; their findings cannot be transferred directly to this app without a classroom study.

Language-driven procedural modeling and vision-language editing support analysis-to-geometry workflows, while single-image reconstruction methods address a different inference route \cite{ref29,ref45,ref43,ref44}. AR registration also requires tracking beyond rendering a model on video \cite{ref30}. These strands motivate the present integration: evidence-aware explanations, generated geometry and learning activities, evaluated separately for identification, software operation and display.

\section{System Methodology}
\subsection{Image Analysis and Procedural Generation}
Figure~\ref{fig:flow} summarizes the workflow. React, Three.js and Capacitor provide the Android interface; FastAPI and Blender 4.5 LTS run on a Windows host. Captures are aligned to the visible camera frame, resized to at most 1536 pixels on the longest side and compressed before upload. Optional additional photographs show the same item from other sides. This preparation is not segmentation or continuous object tracking.
\begin{figure}[!htbp]\centering
\begin{tikzpicture}[node distance=5pt,>=Stealth]
\tikzset{pipelinebox/.style={draw,rounded corners=3pt,text width=228pt,minimum height=21pt,align=center,font=\sffamily\fontsize{7.5}{9}\selectfont,inner sep=3pt}}
\node[pipelinebox,draw=blue!60,fill=blue!7] (a) {Capture image and optional reference views};
\node[pipelinebox,draw=violet!60,fill=violet!7,below=of a] (b) {Analyze material, evidence and geometry parts};
\node[pipelinebox,draw=orange!70,fill=orange!9,below=of b] (c) {Check identity and request another view if uncertain};
\node[pipelinebox,draw=teal!70,fill=teal!7,below=of c] (d) {Generate Python; validate and execute in Blender};
\node[pipelinebox,draw=green!50!black,fill=green!7,below=of d] (e) {Export GLB; display category, 3 Rs and learning tasks};
\foreach \x/\y in {a/b,b/c,c/d,d/e}{\draw[->,black!55] (\x.south)--(\y.north);}
\end{tikzpicture}
\caption{Image-to-model learning workflow.}\label{fig:flow}
\end{figure}

A structured vision response records identity, category, materials, visible clues, uncertainty, electronic features and a named geometry-part plan. The identity gate requests another view when observations are insufficient or confidence is low. A proposed electronic device needs supported device features or explicit confirmation. Hints and confirmations remain separate from visual observations. Since the observations are themselves AI-generated, these checks enforce consistency rather than prove semantic correctness.

After identification passes, a second request receives the analysis and original images and returns Blender \texttt{bpy} code. The configured Reka, Groq and Gemini services support fallback after selected transport, quota, availability or malformed-response failures. Keys remain on the backend. Scripts may construct primitives, curves or custom meshes, but cannot retrieve predefined object models or external textures. Static checks restrict imports, operators, built-ins and loop bounds. Blender executes in a Windows AppContainer without network capability, with a Job Object limiting memory, runtime and process count. At most three validated candidates address syntax, runtime or missing-part errors.

A trusted wrapper checks finite geometry, mesh presence, normals, materials and planned part names, then centers the object and applies a 30,000-triangle and 15-MiB GLB limit. A correctly named but poorly shaped mesh may still pass; structural validation is not visual-fidelity measurement. Captures, analyses, scripts, export metrics and GLBs are stored per job. Completed models are reusable through application routes.

\subsection{Learning Interface and Deployment}
The lesson separates Overview, Waste type, The 3 Rs, 3D/AR and Practice, with direct section access. Material categories include Plastic, Paper/Cardboard, Glass, Metal, Organic, Electronics, Mixed Materials and Unknown. Waste properties are separate fields: biodegradability, compostability, recovery and special handling. They overlap; biodegradable does not automatically mean home-compostable, and non-biodegradable material can still have a recycling route. Uncertain identities retain unknown properties and local-rule qualifications.

The guide and camera-overlay view in Fig.~\ref{fig:learning-view} illustrate these complementary learning functions. Students can rotate and zoom the generated GLB. The demonstrated camera background is an unanchored overlay, not verified plane tracking or calibrated physical scale. New generation uses a USB connection with Android Debug Bridge reverse forwarding from phone port 18000 to host port 8000. The host needs internet access for provider requests; Python and Blender do not run inside the APK. Offline material guides and practice remain available.
\begin{figure}[!htbp]\centering
\begin{minipage}[c]{.48\columnwidth}\centering
\includegraphics[height=80mm]{biodegradable-current.png}\par
{\footnotesize (a) Waste-type guide}
\end{minipage}\hfill
\begin{minipage}[c]{.48\columnwidth}\centering
\includegraphics[height=80mm]{plastic-ar-current.png}\par
{\footnotesize (b) Camera overlay}
\end{minipage}
\caption{Learning guidance and generated-model display.}\label{fig:learning-view}
\end{figure}

\section{Dataset and Evaluation Protocol}
\subsection{Data Audit and Direct App Test}
TrashNet provides 2,527 images in six source classes \cite{ref1}. Three identical-pixel pairs carry conflicting labels; all six files are excluded before splitting, retaining 2,521 images. Twenty near-image pairs are grouped when pHash distance is at most four and dHash distance at most six. A shuffled 20-fold stratified group assignment, seed 2026, allocates folds 0--2 to test, 3--5 to validation and 6--19 to training. Table~\ref{tab:data} records the resulting supports. Paths, decoded pixels and identified hash groups do not overlap across partitions; physical-object identity is unavailable.
\begin{table}[!htbp]
\caption{Dataset Split and App Mapping}\label{tab:data}
\centering\footnotesize\setlength{\tabcolsep}{3pt}\renewcommand{\arraystretch}{1.1}
\begin{tabularx}{\columnwidth}{@{}>{\raggedright\arraybackslash}Xrrr>{\raggedright\arraybackslash}p{.22\columnwidth}@{}}\toprule
\textbf{Source class} & \textbf{Train} & \textbf{Val.} & \textbf{Test} & \textbf{App label}\\\midrule
Cardboard & 282 & 60 & 61 & Paper\\
Glass & 348 & 75 & 75 & Glass\\
Metal & 288 & 61 & 60 & Metal\\
Paper & 415 & 90 & 89 & Paper\\
Plastic & 336 & 72 & 72 & Plastic\\
Trash & 95 & 21 & 21 & Unscored\\\midrule
Total & 1764 & 379 & 378 & ---\\\bottomrule
\end{tabularx}
\end{table}

The direct test, collected on 26--27 October 2026, executes the app's existing image decoding, analysis prompt, response schema, provider fallback and identity gate before Blender. No reference label, filename, hint, municipality or electronic-device confirmation is sent to the AI. The mapping is fixed before predictions: cardboard and paper map to Paper; Plastic, Metal and Glass map directly. The heterogeneous trash class has no one-to-one app counterpart. All 21 trash images are tested and saved, but no app reference category is invented, leaving 357 scorable requests.

Unknown outputs and unmatched categories count as non-matches. Provider failures remain in the primary denominator. Failed images are not retried to obtain preferable answers; after outages, only unattempted images resume. The first 50 outputs are serial; two brief two-worker batches are followed by serial execution and bounded outage backoff. All received outcomes and returned model identifiers are retained. This is a provider-mixture identification evaluation, not a controlled provider or availability comparison. Hash verification confirms 94 unchanged application source/configuration files.

\subsection{Auxiliary Classifier and Metrics}
A separate MobileNetV3-Small network \cite{mobilenetv3} starts from official ImageNet-1K weights and receives six TrashNet outputs. It is trained on 1,764 images and selected on 379 validation images; it is not deployed in the app. Seeds 2026, 42 and 7 share one fixed split, with 2026 predeclared primary. All runs complete 18 epochs: three with a frozen backbone, then full fine-tuning. AdamW uses head learning rate $10^{-3}$, backbone rate $3\times10^{-4}$, weight decay $10^{-4}$, batch size 32 and a cosine fine-tuning schedule. Train-frequency-weighted cross-entropy addresses imbalance.

Training-only augmentation uses random crops to $224\times224$, flips, rotations up to $15^{\circ}$ and mild color jitter. Validation/test use resize-to-256, center crop and ImageNet normalization. Checkpoints maximize validation macro F1, breaking ties by lower validation cross-entropy; six non-improving fine-tuning epochs permit early stopping. All checkpoints are frozen before testing. Fixed comparators are a training-majority predictor and balanced logistic regression ($C=1$) on standardized frozen ImageNet features, fitted on training examples only.

Training uses Python 3.13.7, PyTorch 2.8.0, TorchVision 0.23.0 and an NVIDIA RTX 3050 Laptop GPU with 4 GiB memory. Selected checkpoints occupy approximately 6.2 MB each. Retained evidence includes split manifests, configuration, epoch histories, checkpoint selection and test predictions, alongside the app's raw responses and fixed category mapping.

For mapped app requests, let $N=357$, $V$ denote valid analyses and $C$ label matches. Report all-request agreement $C/N$ and valid-response agreement $C/V$. Per-class F1 and its macro mean are
\begin{equation}
F_{1,k}=\frac{2TP_k}{2TP_k+FP_k+FN_k},\quad
F_{1,\mathrm{macro}}=\frac{1}{K}\sum_{k=1}^{K}F_{1,k}.
\end{equation}
Here $K=4$ for app reference classes and $K=6$ for the classifier. Undefined ratios yield zero. Unknown, other categories and API failures contribute false negatives in failure-inclusive app metrics. Macro precision, macro recall and support-weighted F1 retain the same reference supports. The app's 95\% agreement interval uses 2,000 percentile bootstrap resamples of test hash groups (seed 20261026). Training-seed variation is reported separately.

\section{Results and Discussion}
\subsection{Actual App Identification}
All 378 images are attempted: 368 valid analyses and ten provider failures. On the mapped subset, $V=347$ and $C=314$, yielding 87.96\% agreement with failures retained and 90.49\% among valid responses. Table~\ref{tab:app} reports class metrics with all 357 reference supports. Macro precision, recall and F1 are 0.974, 0.891 and 0.930; weighted F1 is 0.926. The primary agreement interval is [84.49, 91.29]\%. These are material-label agreement estimates under the recorded mapping, not universal disposal correctness.
\begin{table}[!htbp]
\caption{App Identification Results}\label{tab:app}
\centering\footnotesize\setlength{\tabcolsep}{3pt}\renewcommand{\arraystretch}{1.1}
\begin{tabularx}{\columnwidth}{@{}>{\raggedright\arraybackslash}Xr@{}}\toprule
\textbf{Aggregate measure} & \textbf{Result}\\\midrule
All-request agreement & 87.96\% (314/357)\\
Valid-response agreement & 90.49\% (314/347)\\
Macro P / R / F1 & 0.974 / 0.891 / 0.930\\
95\% agreement interval & [84.49, 91.29]\%\\\bottomrule
\end{tabularx}\\[5pt]
\begin{tabularx}{\columnwidth}{@{}>{\raggedright\arraybackslash}Xrrrr@{}}\toprule
\textbf{Class} & \textbf{n} & \textbf{P (\%)} & \textbf{R (\%)} & \textbf{F1}\\\midrule
Paper & 150 & 100.00 & 84.67 & 0.917\\
Plastic & 72 & 94.03 & 87.50 & 0.906\\
Metal & 60 & 98.28 & 95.00 & 0.966\\
Glass & 75 & 97.10 & 89.33 & 0.931\\\bottomrule
\end{tabularx}
\end{table}

Figure~\ref{fig:app} accounts for all mapped outcomes: 314 matches, seven cross-material predictions, 14 Composite outputs, 12 Unknown outputs and ten API failures. Cells contain raw counts, with colors normalized within each reference class. Metal has the highest recall; Paper has the lowest. Paper precision is 1.000 because no other mapped class is predicted as Paper, not because every paper image is recognized. The first two frozen inputs illustrate a taxonomy disagreement and a matching prediction, without selecting only favorable outcomes.
\begin{figure}[!htbp]\centering
\includegraphics[width=\columnwidth]{app_outcomes.pdf}\\[3pt]
\includegraphics[width=.92\columnwidth]{label_examples.pdf}
\caption{App predictions and labeled test examples.}\label{fig:app}
\end{figure}

A clear-answer subset requires a valid category other than Unknown and no further-view request. It covers 318/347 valid analyses (91.64\%) or 89.08\% of all mapped requests, with conditional agreement 303/318 (95.28\%). This selective result must retain its coverage and must not replace the primary result. It is not calibrated confidence or Blender completion. All 21 diagnostic trash images receive valid analyses; their reference label alone cannot establish an app material category. Using predictions as their own ground truth would create circular validation.

Valid outputs come from Groq \texttt{qwen/qwen3.8-27b} (30) and Gemini \texttt{gemini-3.5-flash-lite} (338). Reka produces no valid analysis in this cohort. Access rejection, quota/rate limits and 503 responses are retained in fallback records. These historical observations do not establish current provider guarantees. A separate script reproduces the evidence gate, checks cohort hashes and recomputes metrics from all saved records.

\subsection{Training and Functional Evaluation}
The auxiliary six-class model correctly predicts 348/378 labels in the primary run (92.06\%, macro F1 0.903). Table~\ref{tab:training} retains every training seed and the fixed comparators. Mean accuracy is 91.98\% with sample standard deviation 0.15 percentage points; mean macro F1 is $0.907\pm0.008$. The same test images are reused, so three runs are not three independent datasets. These six-class scores cannot be ranked directly against the app's mapped four-category result.
\begin{table}[!htbp]
\caption{Auxiliary Six-Class Results}\label{tab:training}
\centering\footnotesize\setlength{\tabcolsep}{3pt}\renewcommand{\arraystretch}{1.1}
\begin{tabularx}{\columnwidth}{@{}>{\raggedright\arraybackslash}Xrrr@{}}\toprule
\textbf{Run / comparator} & \textbf{Epoch} & \textbf{Acc. (\%)} & \textbf{Macro F1}\\\midrule
Seed 2026 & 13 & 92.06 & 0.903\\
Seed 42 & 17 & 91.80 & 0.901\\
Seed 7 & 13 & 92.06 & 0.916\\
Mean $\pm$ SD & --- & $91.98\pm0.15$ & $0.907\pm0.008$\\
Frozen features + LR & --- & 87.04 & 0.860\\
Train majority & --- & 23.54 & 0.064\\\bottomrule
\end{tabularx}
\end{table}

The validation and loss curves in Fig.~\ref{fig:training} identify selected epochs 13, 17 and 13. Stars mark the selected checkpoints; the dotted line separates the three frozen-backbone epochs from fine-tuning. Primary validation macro F1 is 0.880 at epoch 13. Loss is plotted as unweighted cross-entropy for comparability, although training gradients use class weights. Test data do not enter checkpoint selection.
\begin{figure}[!htbp]\centering
\includegraphics[width=\columnwidth]{training_curves.pdf}
\caption{Validation scores and training loss.}\label{fig:training}
\end{figure}

Functional verification recorded 45 passing backend tests and 15 frontend utility tests. Retained Blender smoke checks exercise export and selected missing-part/faceless-mesh rejections, while phone views demonstrate stored GLB display. These checks establish selected software behavior; they are not counts of correctly identified physical objects or measures of reconstruction fidelity.

\subsection{Limitations}
The public-data test covers four mapped app materials, not all eight learning categories. Coated packaging can conflict with single-material source labels; no independent relabeling was performed. The cohort is held out from local classifier training, but remote-provider pretraining exposure is unknown. Hash grouping does not prove physical-object separation, and simple backgrounds differ from student camera scenes. The bootstrap interval conditions on this cohort; provider mixture and operational backoff prevent causal provider or availability comparisons.

Neither experiment validates electronics, Organic, Composite, exact product names, biodegradability or local disposal correctness. Camera-overlay images do not establish 6-DoF tracking or physical scale. Geometry quality, generation success over a representative object set, phone frame time and educational gains remain unmeasured. Future evaluation should use independently labeled phone captures across all categories, calibrated geometry references and classroom pre/post and retention measures.

\section{Conclusion}
SmartRecycle AR combines evidence-aware classification, overlapping waste-type guidance, checked procedural geometry and learning activities without predefined object assets. Its direct app evaluation records 314/357 mapped-label matches with failures retained (87.96\%); a separate trained classifier provides complementary six-class evidence. Reproducible records and explicit coverage boundaries support assessment of the implemented system. Wider category validation, geometric fidelity and student learning require further study.
\section*{Acknowledgment}
The authors thank Niha K for project supervision and feedback on waste-type learning.

% Balance the final-page reference columns for this six-page layout.
\IEEEtriggeratref{40}
\begin{thebibliography}{46}
@@BIB@@
\end{thebibliography}
\end{document}
'''
text=preamble+body.replace('@@AUTHORS@@',authors).replace('@@BIB@@',bib)
assert text.count(r'\begin{document}')==1 and text.count(r'\author{')==1
assert 'metal-ar-current.png' not in text and not re.search(r'\bCMF\b|\bBuds\b',text)
assert text.count(r'\begin{figure}')==4 and text.count(r'\begin{table}')==3
entries=lambda s:{k:v.strip() for k,v in re.findall(r'\\bibitem\{([^}]+)\}(.*?)(?=\\bibitem|\\end\{thebibliography\})',s,re.S)}
assert entries(text)==entries(original) and len(entries(text))==46
for label in re.findall(r'\\label\{((?:fig|tab):[^}]+)\}',text):assert text.index(r'\ref{'+label+'}')<text.index(r'\label{'+label+'}'),label
all_cited=set(k.strip() for group in re.findall(r'\\cite\{([^}]+)\}',text) for k in group.split(','))
assert all_cited==set(entries(text))
(OUT/'main.tex').write_text(text,encoding='utf8')
shutil.copy2(BASE/'metrics.json',OUT/'metrics.json')
(OUT/'README.md').write_text('''# Six-page IEEE manuscript

Compile main.tex with pdfLaTeX twice, Tectonic or Overleaf; keep images/.
The metal-category 3D image has been removed. The plastic camera-overlay example
is retained beside waste-type guidance. No named-product case study is included.
The paper keeps the main system, dataset, training, evaluation and limitation topics.
All 45 survey references and the additional MobileNetV3 citation are preserved.
Direct app and auxiliary trained-model results remain explicitly separate.
No app source, dataset, raw predictions or API configuration is modified.
''',encoding='utf8')
print(OUT/'main.tex')
print('Body words:',len(re.findall(r'\b\w+\b',text.split(r'\begin{thebibliography}',1)[0])))
