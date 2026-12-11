"""Add measured independent recognition evidence to a NEW copy of the paper."""
from pathlib import Path
import json
import re
import shutil
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[1]
BASE = PROJECT / 'output/latex/SmartRecycle_IEEE_Updated'
OUT = PROJECT / 'output/latex/SmartRecycle_IEEE_Recognition_Results'
OUT.mkdir(exist_ok=True)
(OUT/'images').mkdir(exist_ok=True)
text = (BASE/'main.tex').read_text(encoding='utf8')
original_bibliography = text.split(r'\begin{thebibliography}{45}',1)[1]
for path in (BASE/'images').glob('*'):
    shutil.copy2(path, OUT/'images'/path.name)
for name in ['dataset_split','learning_curves','confusion_matrix']:
    shutil.copy2(ROOT/f'figures/{name}.pdf',OUT/f'images/{name}.pdf')

result = json.loads((ROOT/'runs/test_evaluation.json').read_text())
summary = json.loads((ROOT/'data/summary.json').read_text())
protocol = json.loads((ROOT/'protocol.json').read_text())
verification = json.loads((ROOT/'evidence_verification.json').read_text())
primary = result['models']['mobilenet_seed_2026']
assert summary['retained_images'] == 2521
assert {s: sum(v.values()) for s,v in summary['split_counts'].items()} == {'train':1764,'validation':379,'test':378}
assert primary['n'] == 378 and verification['app_files_verified_unchanged'] == 94
seed_summary = result['seed_summary']
ci = result['primary_confidence_intervals']
lr = result['models']['frozen_feature_logistic']
majority = result['models']['train_majority']
classes = result['classes']
history = pd.read_csv(ROOT/'runs/seed_2026/history.csv')
selected = json.loads((ROOT/'runs/seed_2026/training_complete.json').read_text())
epoch = selected['selected_epoch']
val = float(history.loc[history.epoch==epoch,'validation_macro_f1'].iloc[0])
matrix = np.asarray(primary['confusion_matrix'])
off_diagonal = matrix.copy()
np.fill_diagonal(off_diagonal,0)
error_row,error_col = np.unravel_index(off_diagonal.argmax(),off_diagonal.shape)
worst_class = min(classes,key=lambda c: primary['classification_report'][c]['f1-score'])
pct = lambda x: f'{100*x:.2f}'

abstract = rf'''
Students need explanations for waste categories as well as labels. SmartRecycle AR connects a photographed item with visible clues, waste-type guidance, reduce, reuse and recycle activities, and a newly generated Blender model. Generated Python is checked before restricted execution, and validated geometry is exported as a GLB for an Android viewer. To add quantitative recognition evidence without changing the deployed app, we train a separate MobileNetV3-Small material classifier on TrashNet. A duplicate audit excludes six files in three identical-image pairs with conflicting labels; perceptual grouping then separates 2,521 images into 1,764 training, 379 validation and 378 held-out test examples. Checkpoints are selected using validation macro F1 across three predeclared training seeds. Test accuracy is {pct(seed_summary['accuracy']['mean'])}\% $\pm$ {pct(seed_summary['accuracy']['sample_sd'])} percentage points, with macro F1 {seed_summary['macro_f1']['mean']:.3f} $\pm$ {seed_summary['macro_f1']['sample_sd']:.3f}. The primary run correctly classifies {primary['correct']} of 378 test images. Saved checkpoints, predictions, confusion matrices and learning curves support reproducibility. The benchmark covers six material labels under dataset conditions; it does not measure the existing AI service, product-name identification, electronic waste or live-camera generalization. Software checks and real phone examples separately demonstrate the app's procedural-model and learning interfaces. Reconstruction fidelity, surface anchoring and student learning gains remain unmeasured.
'''
text = re.sub(r'\\begin\{abstract\}.*?\\end\{abstract\}',lambda m:r'\begin{abstract}'+abstract+r'\end{abstract}',text,count=1,flags=re.S)
text = text.replace('The paper reports three system-level contributions:', 'The paper reports four system-level contributions:')
needle = r'\item A section-based learning interface that links material categories with overlapping waste-type labels, the 3 Rs and practice, illustrated by saved objects from three different material categories.'
assert needle in text
text = text.replace(needle,needle + '\n' + r'\item A reproducible, independent material-recognition experiment with duplicate-aware data separation, three training seeds and held-out metrics, kept separate from the deployed AI service.')
text = text.replace('Recognition accuracy, geometric resemblance and learning outcomes require separate studies.',
                    'The separate six-class benchmark measures material recognition under dataset conditions; deployed-app accuracy, geometric resemblance and learning outcomes require further studies.')
text = text.replace('No physical calibration, recognition benchmark, frame-rate study or participant experiment was performed.',
                    'These demonstrations are separate from the independent recognition benchmark below. No physical calibration, phone frame-rate study or participant experiment was performed.')
text = text.replace('the table explicitly identifies recognition accuracy, geometric fidelity and learning gains as unmeasured.',
                    'the table identifies deployed-app recognition accuracy, geometric fidelity and learning gains as unmeasured; the independent classifier is evaluated separately.')
text = text.replace('Recognition, fidelity and learning gains & Not measured',
                    'App recognition, fidelity and learning gains & Not measured')

benchmark_method = r'''
\subsection{Independent Material-Recognition Experiment}\label{sec:recognition-protocol}
The recognition study is an isolated research experiment, not a replacement for the running app's AI service. A MobileNetV3-Small network \cite{mobilenetv3} starts from the official TorchVision ImageNet-1K weights and receives a six-output classification head. This is transfer learning rather than training the entire network from random initialization. Training scripts, data, checkpoints and figures live in a separate experiment directory. Hash checks confirm that 94 fingerprinted app source and configuration files remain unchanged; the Android package and backend routes are not altered.

TrashNet \cite{ref1} provides 2,527 images labeled cardboard, glass, metal, paper, plastic and trash. The author repository and exact revision are recorded with the downloaded archive hash. Most images show one item against white posterboard, so they differ from cluttered camera scenes. The dataset does not contain the app's Electronics, Organic or Mixed Materials classes. Paper and cardboard are also separate benchmark labels even though the app groups them in its material guide; benchmark scores therefore cannot be substituted for eight-category app accuracy.

Before splitting, decoded-pixel hashes identify three pairs of identical images carrying conflicting labels. All six files are excluded as ambiguous rather than choosing which label is correct. Among the remaining 2,521 images, 20 similar-image pairs are linked when their 64-bit perceptual hashes differ by at most four bits and their difference hashes by at most six. Connected components form split groups. A fixed, shuffled 20-fold stratified group assignment, with seed 2026, allocates folds 0--2 to test, 3--5 to validation and 6--19 to training. The resulting counts are 1,764, 379 and 378, respectively, with no path, pixel-hash or group overlap. The class supports in Fig.~\ref{fig:dataset-split} show that trash is the smallest class. These groups reduce near-duplicate leakage, but the source supplies no physical-object identifiers, so object-disjointness is not established.
\begin{figure}[!htbp]\centering
\includegraphics[width=\columnwidth]{dataset_split.pdf}
\caption{Benchmark data split.}\label{fig:dataset-split}
\end{figure}

Three runs use training seeds 2026, 42 and 7 on the same frozen split. The maximum is 18 epochs, with three epochs training the classifier while freezing the feature extractor, followed by full fine-tuning. AdamW uses a head learning rate of $10^{-3}$, a backbone rate of $3\times10^{-4}$, weight decay $10^{-4}$, and batch size 32; fine-tuning follows a cosine schedule. Training-frequency weights balance the cross-entropy objective. Random resized crops to $224\times224$, horizontal flips, rotations up to $15^{\circ}$ and mild color jitter are applied only to training images. Validation and test use the official resize-to-256, center-crop-to-224 and ImageNet-normalization transform.

The checkpoint with highest validation macro F1 is retained, with lower validation cross-entropy resolving ties; six fine-tuning epochs without improvement trigger early stopping. All three checkpoints are selected before the test set is evaluated. Seed 2026 is declared the primary run before training, not selected for its test score. Comparators are a training-majority predictor and balanced logistic regression with fixed $C=1$ on frozen MobileNet features; feature standardization and regression fitting use training examples only. No hyperparameter search is conducted on the test set.

\subsection{Recognition Metrics and Uncertainty}
For $N$ test images, accuracy is the fraction of correct predictions. For class $k$, precision $P_k=TP_k/(TP_k+FP_k)$ and recall $R_k=TP_k/(TP_k+FN_k)$ determine its F1. Macro F1 gives every class equal weight:
\begin{equation}
\begin{aligned}
\mathrm{Accuracy}&=\frac{1}{N}\sum_{i=1}^{N}\mathbf{1}[\hat y_i=y_i],\\
F_{1,\mathrm{macro}}&=\frac{1}{6}\sum_{k=1}^{6}\frac{2P_kR_k}{P_k+R_k}.
\end{aligned}
\end{equation}
Undefined class ratios are assigned zero. Weighted F1 uses class support; balanced accuracy is mean class recall. The confusion matrix retains raw counts and within-class percentages. Primary-run 95\% intervals use the 2.5th and 97.5th percentiles of 2,000 bootstrap samples of test groups, with seed 901. Training-seed mean and sample standard deviation describe optimization variation on one fixed split, not three independent test datasets. Scripts recompute all reported metrics from saved probability arrays and retain the split manifest, epoch histories and checkpoint hashes.
'''
anchor = r'\section{Results and Discussion}\label{sec:results}'
assert anchor in text
text = text.replace(anchor,benchmark_method+'\n'+anchor,1)

comparison_rows = []
for label, values in [('Train majority',majority),('Frozen features + LR',lr),('Fine-tuned (primary)',primary)]:
    comparison_rows.append(f"{label} & {pct(values['accuracy'])} & {100*values['macro_f1']:.2f} & {100*values['weighted_f1']:.2f} " + r'\\')
comparison_rows.append(r'Fine-tuned (3 seeds) & ' + f"${pct(seed_summary['accuracy']['mean'])}\\pm{pct(seed_summary['accuracy']['sample_sd'])}$ & "
                       + f"${100*seed_summary['macro_f1']['mean']:.2f}\\pm{100*seed_summary['macro_f1']['sample_sd']:.2f}$ & "
                       + f"${100*seed_summary['weighted_f1']['mean']:.2f}\\pm{100*seed_summary['weighted_f1']['sample_sd']:.2f}$ " + r'\\')
per_class_rows = []
for name in classes:
    row = primary['classification_report'][name]
    per_class_rows.append(f"{name.capitalize()} & {int(row['support'])} & {pct(row['precision'])} & {pct(row['recall'])} & {pct(row['f1-score'])} " + r'\\')

gap = 100*(seed_summary['accuracy']['mean']-lr['accuracy'])
comparison_sentence = (f'The fine-tuned mean exceeds the frozen-feature baseline by {gap:.2f} percentage points in accuracy.'
                       if gap>=0 else f'The frozen-feature baseline is {-gap:.2f} percentage points higher in accuracy than the fine-tuned mean.')
recognition_results = rf'''
\subsection{{Held-Out Material-Recognition Results}}\label{{sec:recognition-results}}
The independent classifier correctly predicts {primary['correct']} of the 378 held-out images in the predeclared primary run, giving accuracy {pct(primary['accuracy'])}\%, macro F1 {primary['macro_f1']:.3f}, weighted F1 {primary['weighted_f1']:.3f}, balanced accuracy {pct(primary['balanced_accuracy'])}\% and Matthews correlation coefficient {primary['mcc']:.3f}. The group-bootstrap 95\% intervals are [{pct(ci['accuracy'][0])}, {pct(ci['accuracy'][1])}]\% for accuracy and [{ci['macro_f1'][0]:.3f}, {ci['macro_f1'][1]:.3f}] for macro F1. These intervals condition on the available dataset and grouping rule; they do not quantify generalization to phone-camera scenes.

Across all three training seeds, mean accuracy is {pct(seed_summary['accuracy']['mean'])}\% with sample standard deviation {pct(seed_summary['accuracy']['sample_sd'])} percentage points; macro F1 is {seed_summary['macro_f1']['mean']:.3f} $\pm$ {seed_summary['macro_f1']['sample_sd']:.3f}. Table~\ref{{tab:recognition-comparison}} compares these measured results with both fixed baselines. {comparison_sentence} The same 378 images are reused for every model, so the three runs do not increase the independent test sample to 1,134. No comparison with published TrashNet scores is made because splitting and duplicate handling differ.
\begin{{table}}[!htbp]
\caption{{Recognition Results}}\label{{tab:recognition-comparison}}
\centering\footnotesize\setlength{{\tabcolsep}}{{3pt}}\renewcommand{{\arraystretch}}{{1.15}}
\begin{{tabularx}}{{\columnwidth}}{{@{{}}>{{\raggedright\arraybackslash}}Xrrr@{{}}}}\toprule
\textbf{{Model}} & \textbf{{Acc. (\%)}} & \textbf{{Macro F1 (\%)}} & \textbf{{Wt. F1 (\%)}}\\\midrule
''' + '\n'.join(comparison_rows) + r'''
\bottomrule\end{tabularx}
\end{table}
'''
recognition_results += rf'''
Checkpoint selection follows validation behavior rather than the final epoch. The learning curves in Fig.~\ref{{fig:recognition-learning}} mark each run's selected checkpoint and compare training and validation cross-entropy for the primary seed. Its retained checkpoint is epoch {epoch}, with validation macro F1 {val:.3f}. Loss values in the plot are unweighted cross-entropy for comparability, although training gradients use class weights. These curves document optimization and selection; the test set does not enter the stopping rule.
\begin{{figure}}[!htbp]\centering
\includegraphics[width=\columnwidth]{{learning_curves.pdf}}
\caption{{Classifier learning curves.}}\label{{fig:recognition-learning}}
\end{{figure}}

Aggregate accuracy hides class-specific errors. The primary confusion matrix in Fig.~\ref{{fig:recognition-confusion}} shows counts and row-normalized percentages, while Table~\ref{{tab:recognition-classes}} gives precision, recall and F1 with each class's test support. The lowest F1 is for {worst_class}, at {primary['classification_report'][worst_class]['f1-score']:.3f}. The most frequent off-diagonal error is {classes[error_row]} predicted as {classes[error_col]} ({off_diagonal[error_row,error_col]} images). Trash has only 21 test examples, so its estimate is especially sensitive to individual errors. These failures are retained alongside successful examples in the saved prediction records.
\begin{{figure}}[!htbp]\centering
\includegraphics[width=\columnwidth]{{confusion_matrix.pdf}}
\caption{{Test confusion matrix.}}\label{{fig:recognition-confusion}}
\end{{figure}}
\begin{{table}}[!htbp]
\caption{{Per-Class Recognition}}\label{{tab:recognition-classes}}
\centering\footnotesize\setlength{{\tabcolsep}}{{3pt}}\renewcommand{{\arraystretch}}{{1.15}}
\begin{{tabularx}}{{\columnwidth}}{{@{{}}>{{\raggedright\arraybackslash}}Xrrrr@{{}}}}\toprule
\textbf{{Class}} & \textbf{{n}} & \textbf{{P (\%)}} & \textbf{{R (\%)}} & \textbf{{F1 (\%)}}\\\midrule
''' + '\n'.join(per_class_rows) + r'''
\bottomrule\end{tabularx}
\end{table}

This result is evidence of a trained six-class material classifier under the frozen public-dataset protocol. It is not the accuracy of the app's Reka, Groq or Gemini analysis, which remains unchanged. The experiment also does not test object localization, exact product names, electronic waste, biodegradability, municipal collection decisions or 3D similarity. A defensible app-level accuracy claim still needs independently labeled phone captures and a direct evaluation of the deployed service.
'''
anchor = r'\subsection{Electronic Device: CMF Buds Charging Case}'
text = text.replace(anchor,recognition_results+'\n'+anchor,1)

limitations = r'''
The benchmark introduces additional limits. The split is protected against exact and hash-near duplicates, but physical-object identities are unavailable; other views of the same item may remain across partitions. Six contradictory-label files were excluded before model fitting, while the rest of the author's annotations are used without independent relabeling. White posterboard backgrounds, small trash-class support, ImageNet pretraining and one fixed split limit the scope. The three seeds measure training variation only. Neither a high material score nor a confidence output proves that an arbitrary device, composite package or empty camera frame is recognized correctly.

'''
anchor = 'A broader study should use held-out objects with teacher-reviewed labels'
assert anchor in text
text = text.replace(anchor,limitations+anchor,1)
old = 'The next step is to measure recognition, geometric resemblance and learning with an independently reviewed object set and a classroom study.'
assert old in text
text = text.replace(old,rf'The isolated TrashNet experiment adds held-out evidence for six-class material recognition, with mean accuracy {pct(seed_summary["accuracy"]["mean"])}\% across three seeds. It preserves the deployed app and does not establish its live recognition accuracy. The next step is direct evaluation on independently reviewed phone captures, followed by geometry and classroom studies.')
# The existing trigger at reference 30 also balances the new final page.
text = text.replace(r'\begin{thebibliography}{45}',r'\begin{thebibliography}{46}')
new_ref = r'''\bibitem{mobilenetv3}
A. Howard et al., ``Searching for MobileNetV3,'' in Proc. IEEE/CVF Int. Conf. Comput. Vis. (ICCV), 2019, pp. 1314--1324. [Online]. Available: \url{https://openaccess.thecvf.com/content_ICCV_2019/html/Howard_Searching_for_MobileNetV3_ICCV_2019_paper.html}
'''
text = text.replace(r'\end{thebibliography}',new_ref+'\n'+r'\end{thebibliography}',1)
# The original 45 bibliography entries are unchanged; the architecture source is
# additional methodological attribution, not a replacement literature record.
assert len(re.findall(r'\\bibitem\{',text))==46
for entry in re.findall(r'\\bibitem\{([^}]+)\}',original_bibliography):
    assert r'\bibitem{' + entry + '}' in text
assert 'visualdiscussion' not in text
(OUT/'main.tex').write_text(text,encoding='utf8')
(OUT/'recognition_metrics.json').write_text(json.dumps(result,indent=2))
print(OUT/'main.tex')
