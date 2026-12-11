"""Prepare a general system/evaluation manuscript without a product case study."""
from pathlib import Path
import json
import re
import shutil

ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parents[1]
BASE=PROJECT/'output/latex/SmartRecycle_IEEE_App_Evaluation'
OUT=PROJECT/'output/latex/SmartRecycle_IEEE_Submission_Final'
OUT.mkdir(exist_ok=True);(OUT/'images').mkdir(exist_ok=True)
text=(BASE/'main.tex').read_text(encoding='utf8')
original=text
metrics=json.loads((BASE/'metrics.json').read_text())
trained=json.loads((PROJECT/'experiments/waste_recognition/runs/test_evaluation.json').read_text())
data=json.loads((PROJECT/'experiments/waste_recognition/data/summary.json').read_text())
assert metrics['complete'] and metrics['scorable_correct']==314 and metrics['scorable_attempted']==357

def replace(old,new):
    global text
    assert text.count(old)==1,(old[:90],text.count(old))
    text=text.replace(old,new,1)

oldtitle='SmartRecycle AR: Evidence-Aware Waste Sorting Education Through Image-Driven Procedural 3D Modeling'
newtitle='SmartRecycle AR: Evidence-Aware Waste Classification and Procedural 3D Visualization for Recycling Education'
assert text.count(oldtitle)==2
text=text.replace(oldtitle,newtitle)
text=text.replace('% Editable source reconstructed from the final forty-five-reference manuscript.',
    '% IEEE conference manuscript: general system design and measured evaluation.')
abstract=r'''SmartRecycle AR supports waste-sorting education through an Android application that connects image-based material explanations, waste-type guidance and procedurally generated 3D visualization. A structured visual analysis guides Blender Python generation; validation and restricted execution precede GLB export and interactive viewing. The learning interface separates material, biodegradability, compostability, recovery and special handling. Evaluation combines a fixed public-data identification test, an auxiliary transfer-learning experiment and functional verification. The existing app identification stage processes 378 TrashNet images without reference labels or user hints in its requests. A predeclared mapping yields 357 scorable images across four material categories; the other 21 images are retained for diagnostic analysis. The app matches 314 reference labels, giving 87.96\% agreement with service failures retained and 90.49\% among valid responses. All-request macro F1 is 0.930. A separate six-class MobileNetV3-Small experiment achieves mean accuracy 91.98\% with a sample standard deviation of 0.15 percentage points across three training seeds; this model is not deployed in the app. Saved predictions, class metrics, learning curves and camera-overlay demonstrations document the evaluated behavior. Public-label compatibility, unknown provider pretraining exposure and limited category coverage constrain interpretation. Exact product recognition, biodegradability correctness, geometric fidelity, surface anchoring and educational gains remain outside the measured claims.'''
text=re.sub(r'\\begin\{abstract\}.*?\\end\{abstract\}',lambda _:r'\begin{abstract}'+'\n'+abstract+'\n'+r'\end{abstract}',text,count=1,flags=re.S)
replace("A student deciding what to do with an unwanted item must connect its appearance with its function, materials and available collection routes. These are related but different judgments. An earbud charging case may have a plastic body but still require electronic-waste collection. Its empty cardboard box is packaging. Coatings, bonded layers and contamination can also make a single-bin answer misleading. Waste-image classification provides a useful starting point \\cite{ref1,ref2}; an educational application must explain the suggestion and help the student choose a responsible next step.",
    "Waste-sorting decisions depend on an item's material, function, condition and available collection routes. These properties are related but not interchangeable: material recognition alone cannot establish recyclability, and a recyclable material may require special handling when it forms part of a powered device. Coatings, bonded layers and contamination further complicate single-bin classification. Image-based waste recognition offers a useful starting point \\cite{ref1,ref2}; an educational application should explain the available evidence and support a responsible next step.")
replace("SmartRecycle AR addresses this task through an Android application. A student photographs one item, reviews the suggested category and its supporting clues, explores a generated 3D representation, and considers reduce, reuse and recycle actions. The updated lesson also explains the item's waste type. Material guides and practice remain available without the generation service, while a notebook stores completed discoveries. The app is now displayed as \\emph{The Recycle App}; SmartRecycle AR is retained here as the project name.",
    "SmartRecycle AR addresses this task through an Android application, displayed as \\emph{The Recycle App}. A student photographs an item, reviews a suggested category and its supporting clues, explores a generated 3D representation, and considers reduce, reuse and recycle actions. Separate waste-type guidance explains breakdown, composting, recovery and special handling. Material guides and practice remain available without the generation service, and a notebook stores completed discoveries.")
replace('These are implemented navigation changes, not a measured usability improvement.',
    'The interface supports direct access to learning activities; usability improvement has not been measured.')
replace('This replaces a long results page that required scrolling past unrelated content. ',
    'This organization limits the content displayed at one time. ')
text=text.replace('The updated app also uses shorter AI replies,','The assistant uses concise replies,')
text=text.replace('The expanded guide in Fig.~\\ref{fig:waste}(a)','The guide in Fig.~\\ref{fig:waste}(a)')
text=text.replace('The plastic toy assessment in Fig.~\\ref{fig:waste}(b)',
    'The material assessment in Fig.~\\ref{fig:waste}(b)')
replace('The implementation uses React, Three.js, React Three Fiber, Capacitor Android, FastAPI, Python and portable Blender 4.5 LTS. Verification was refreshed on 26 October 2026 using the Windows project and a USB-connected Samsung Galaxy A56. The new screenshots were captured directly from the running Android app. Earlier captures and retained job artifacts are identified separately from the refreshed interface.',
    'The implementation uses React, Three.js, React Three Fiber, Capacitor Android, FastAPI, Python and portable Blender 4.5 LTS. Functional verification was recorded on 26 October 2026 using a Windows host and a USB-connected Android smartphone. Interface images were captured from the running application. Retained geometry artifacts support the rendering demonstrations, while the public-data evaluation below provides separate recognition evidence.')
replace('Three objects were selected to illustrate different teaching cases: a CMF Buds charging case (Electronics), a metal water bottle (Metal), and a plastic coil toy (Plastic). They are development examples rather than a random or balanced evaluation set. Model counts come from the retained export metrics, and byte sizes come from the saved GLBs. These three development demonstrations are separate from the public-data recognition experiment below. No physical calibration, phone frame-rate study or participant experiment was performed.',
    'Retained artifacts from Electronics, Metal and Plastic illustrate export, storage and camera-overlay display across material categories. These are development demonstrations, not a random or balanced object-recognition test. Geometry counts and byte sizes come from their saved export records. No physical calibration, phone frame-rate study or participant experiment was performed; these dimensions are distinct from the measured public-data classification task.')

# Replace the one-column mapping with a fuller six-class training/test breakdown.
start=text.index(r'\begin{table}[!htbp]'+'\n'+r'\caption{Dataset Label Mapping}')
end=text.index(r'\end{table}',start)+len(r'\end{table}')
mapping={'cardboard':'Paper','glass':'Glass','metal':'Metal','paper':'Paper','plastic':'Plastic','trash':'Unscored'}
partition_rows=[]
for c in data['classes']:
    tr,va,te=[data['split_counts'][s][c] for s in ['train','validation','test']]
    partition_rows.append(f"{c.capitalize()} & {tr} & {va} & {te} & {mapping[c]} "+r'\\')
table=r'''\begin{table}[!htbp]
\caption{Dataset Partition and Label Mapping}\label{tab:app-mapping}
\centering\footnotesize\setlength{\tabcolsep}{3pt}\renewcommand{\arraystretch}{1.12}
\begin{tabularx}{\columnwidth}{@{}>{\raggedright\arraybackslash}Xrrr>{\raggedright\arraybackslash}p{.22\columnwidth}@{}}\toprule
\textbf{Source class} & \textbf{Train} & \textbf{Val.} & \textbf{Test} & \textbf{App label}\\\midrule
'''+ '\n'.join(partition_rows)+r'''
\midrule
Total & 1764 & 379 & 378 & ---\\\bottomrule
\end{tabularx}
\end{table}'''
text=text[:start]+table+text[end:]

# Include all seed outcomes explicitly without mixing the four- and six-class tasks.
anchor='The learning curves in Fig.~\\ref{fig:aux-learning}'
assert text.count(anchor)==1
rows=[]
for seed in [2026,42,7]:
    r=trained['models'][f'mobilenet_seed_{seed}']
    epoch=json.loads((PROJECT/f'experiments/waste_recognition/runs/seed_{seed}/training_complete.json').read_text())['selected_epoch']
    rows.append(f"{seed} & {epoch} & {100*r['accuracy']:.2f} & {r['macro_f1']:.3f} "+r'\\')
seed_table=r'''Table~\ref{tab:training-runs} records every validation-selected run. The standard deviation summarizes optimization variation on one fixed test cohort, not uncertainty from independent datasets.
\begin{table}[!htbp]
\caption{Auxiliary Classifier Results}\label{tab:training-runs}
\centering\footnotesize\setlength{\tabcolsep}{3pt}\renewcommand{\arraystretch}{1.12}
\begin{tabularx}{\columnwidth}{@{}>{\raggedright\arraybackslash}Xrrr@{}}\toprule
\textbf{Training seed} & \textbf{Epoch} & \textbf{Accuracy (\%)} & \textbf{Macro F1}\\\midrule
'''+ '\n'.join(rows)+r'''
\midrule
Mean $\pm$ SD & --- & $91.98\pm0.15$ & $0.907\pm0.008$\\\bottomrule
\end{tabularx}
\end{table}

'''
text=text.replace(anchor,seed_table+anchor,1)

# Remove the named-product case section entirely, including its photographs.
start=text.index(r'\subsection{Electronic Device: CMF Buds Charging Case}')
end=text.index(r'\subsection{Additional Categories: Metal and Plastic}',start)
text=text[:start]+text[end:]
start=text.index(r'\subsection{Additional Categories: Metal and Plastic}')
end=text.index(r'\subsection{Learning Flow and Interpretation}',start)
general_geometry=r'''\subsection{Procedural Geometry and Camera-Overlay Display}
The generation workflow is intended to handle varied silhouettes, component arrangements and material appearances through a common image-to-part-plan-to-mesh process. Retained camera-overlay views in Fig.~\ref{fig:category-overlays} illustrate two material categories with different geometric structures. Curved closed surfaces, separate components and open structures can be exported and viewed through the same GLB pipeline. These images show functional display of selected saved artifacts; they do not measure category-wide generation success or visual resemblance to arbitrary input objects.
\begin{figure}[!htbp]\centering
\screenpanel{metal-ar-current.png}{60mm}{(a) Metal category}\hfill
\screenpanel{plastic-ar-current.png}{60mm}{(b) Plastic category}
\caption{Camera-overlay visualization.}\label{fig:category-overlays}
\end{figure}

Overlay placement, scale and orientation are viewer-controlled, and the demonstrated mode is not anchored to a detected physical surface. Material appearance also depends on lighting and shader interpretation, so a valid export is insufficient evidence of photometric accuracy. The separate waste-type fields in Fig.~\ref{fig:waste} preserve the distinction between an item's material and its biodegradability, compostability or recovery route. Missing assessments remain unassessed rather than being inferred from the material category.

The export records in Table~\ref{tab:objects} provide one retained artifact per listed category. Triangle count, mesh count and GLB size describe output complexity rather than reconstruction quality. All three artifacts are below the configured triangle and file-size limits. They were retained from development and reopened for display; the table is not a new-generation success-rate experiment or an estimate of typical complexity for an entire category.
\begin{table}[!htbp]
\caption{Retained Geometry Artifacts}\label{tab:objects}
\centering\footnotesize\setlength{\tabcolsep}{3pt}\renewcommand{\arraystretch}{1.15}
\begin{tabularx}{\columnwidth}{@{}>{\raggedright\arraybackslash}Xrrr@{}}\toprule
\textbf{Material category} & \textbf{Triangles} & \textbf{Meshes} & \textbf{GLB bytes}\\\midrule
Electronics & 314 & 3 & 13\,208\\
Metal & 2360 & 2 & 49\,148\\
Plastic & 4608 & 1 & 112\,076\\\bottomrule
\end{tabularx}
\end{table}

'''
text=text[:start]+general_geometry+text[end:]

replace('The three examples were selected during development, and the CMF case used a hint and user confirmation. Repeated photos of one object are not independent items. Provider versions, lighting, occlusion, input hints and stochastic generation can change the result. Qualitative confidence is not calibrated, and structural part checks cannot establish semantic correctness. The prototype does not comprehensively evaluate watertightness, physical dimensions, adversarial safety or real-time phone performance.',
    'The geometry demonstrations were selected during development. Hints and explicit confirmation may be used in that workflow, whereas the public-data identification experiment uses neither. Repeated photographs of one physical item are not independent evaluation units. Provider versions, lighting, occlusion and stochastic generation can change outputs. Qualitative confidence is not calibrated, and structural part checks cannot establish semantic correctness. Watertightness, physical dimensions, adversarial safety and real-time phone performance were not comprehensively evaluated.')
replace('These retained screenshots come from the earlier layout; the current app presents the activities in separate subsections. Their role is to illustrate the implemented teaching sequence, whose educational effect still requires evaluation.',
    'These screenshots illustrate feedback and practical actions within the implemented teaching sequence. The activities are accessible through separate subsections, and their educational effect still requires evaluation.')
text=text.replace('The refreshed run passed 45 backend tests and 15 frontend utility tests.',
    'Functional verification recorded 45 passing backend tests and 15 passing frontend utility tests.')
text=text.replace('The revised app separates biodegradability, compostability, recovery and special handling,',
    'The application separates biodegradability, compostability, recovery and special handling,')
text=text.replace('To retain evidence of model training without replacing the app, an auxiliary MobileNetV3-Small',
    'In a separate supervised baseline, a MobileNetV3-Small network')
text=text.replace('This classifier is never installed in the app.',
    'This classifier is not deployed in the app.')
text=text.replace('Current software checks and genuine phone views support functional operation for selected cases in Electronics, Metal and Plastic.',
    'Software checks and phone views support selected stages of the implementation across multiple material categories.')

# Preserve empirical safeguards while avoiding a narrative centered on one case.
old="The first six frozen cases in Fig.~\\ref{fig:app-examples} connect the numeric evaluation to actual inputs and saved app outputs. The cardboard image in panel (a) maps to Paper in the dataset protocol but receives Composite from the app; the photo alone does not independently verify a coating. The glass, metal and paper examples in panels (b)--(d) match their mapped labels. The crushed plastic bottle in panel (e) receives Unknown, illustrating a retained non-answer rather than a forced material label. Panel (f) belongs to the author's trash class and receives Composite; it is displayed but not declared correct or incorrect. These cases were selected by frozen order, not by outcome, and show backend identification records paired with their input images."
new="Figure~\\ref{fig:app-examples} pairs the first six frozen dataset images with their reference mappings and saved app outputs. The panels include matching material predictions, an alternative category, an Unknown response and a diagnostic-only source label. These outcomes illustrate the distinction between a label match, an uncertain answer and a taxonomy mismatch. A photograph alone does not independently verify hidden coatings or material layers. Selection follows the frozen cohort order rather than prediction quality, and the displayed descriptions are backend identification records paired with input images."
replace(old,new)

# Let the next section use remaining column space after its preceding float.
text,n=re.subn(r'\\FloatBarrier\s*(?=\\section\{Methodology and System Design\})','',text,count=1)
assert n==1
text,n=re.subn(r'\\FloatBarrier\s*(?=\\subsection\{Procedural Geometry and Camera-Overlay Display\})','',text,count=1)
assert n==1
text=text.replace(r'\IEEEtriggeratref{31}', r'\IEEEtriggeratref{37}')

assert not re.search(r'CMF|Buds|charging case|lens\\_unit|fig:cmf',text,re.I)
assert text.count(r'\begin{figure}')==8 and text.count(r'\begin{table}')==8
entries=lambda s:dict(re.findall(r'\\bibitem\{([^}]+)\}(.*?)(?=\\bibitem|\\end\{thebibliography\})',s,re.S))
assert entries(text)==entries(original) and len(entries(text))==46
for label in re.findall(r'\\label\{((?:fig|tab):[^}]+)\}',text):
    assert text.index(r'\ref{'+label+'}')<text.index(r'\label{'+label+'}'),label
for p in (BASE/'images').glob('*'):
    if p.name.lower().startswith('cmf'):continue
    shutil.copy2(p,OUT/'images'/p.name)
(OUT/'main.tex').write_text(text,encoding='utf8')
shutil.copy2(BASE/'metrics.json',OUT/'metrics.json')
(OUT/'README.md').write_text('''# Final IEEE double-column manuscript

Compile main.tex with pdfLaTeX twice, Tectonic or Overleaf. Preserve images/.
The manuscript describes the general waste-education system, dataset protocol,
direct app-output evaluation and separate MobileNetV3 training experiment.
It contains no named-product case study; retained geometry is presented by category.

Measured app result: 314/357 (87.96%) with provider failures retained;
314/347 (90.49%) among valid analyses; macro F1 0.930 across four reference classes.
All 378 test images were attempted; 21 trash cases are diagnostic-only by design.
The auxiliary trained model is not deployed in the app and has a different task.
Original 45 literature records and the additional MobileNetV3 citation are preserved.
The existing app, earlier papers, dataset and predictions are not modified.
IEEE double-column formatting is used; no specific conference/page limit was supplied.
''',encoding='utf8')
print(OUT/'main.tex')
