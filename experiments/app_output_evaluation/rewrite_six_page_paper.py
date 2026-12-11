"""Edit the manuscript's prose; retain the frozen evidence, assets and bibliography."""
from pathlib import Path
import hashlib
import json
import re
import zipfile

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / 'output/latex/SmartRecycle_IEEE_Six_Page'
BASELINE = ROOT / 'output/research/SmartRecycle_IEEE_Six_Page_Source.zip'
with zipfile.ZipFile(BASELINE) as bundle:
    original = bundle.read('main.tex').decode('utf8').replace('\r\n', '\n')

revisions = {
'SmartRecycle AR connects image-based': r'''SmartRecycle AR is an Android application designed to help students connect a photographed item with its material, waste properties and possible reuse or disposal options. Structured image analysis guides checked Blender Python, restricted execution and GLB export for interactive viewing. We evaluated the existing identification stage on 378 TrashNet images without supplying labels or hints. A mapping fixed in advance allowed four material categories to be scored on 357 images; the remaining 21 trash images were retained for diagnostic review. The app matched 314 labels, giving 87.96\% agreement with service failures included and 90.49\% among valid responses. All-request macro F1 was 0.930. A separate six-class MobileNetV3-Small experiment achieved mean accuracy of 91.98\% across three training seeds; this classifier is not deployed in the app. Saved predictions, learning curves and display examples document the implementation. The results concern material-label agreement, leaving 3D fidelity, biodegradability correctness, physical anchoring and learning gains unverified.''',

'Waste-sorting decisions depend on': r'''A paper cup may have a lining that is barely visible in a photograph. An apparently simple item can therefore raise several questions: what is it made of, can its parts be separated, and where will the local collection service accept it? Material recognition addresses only part of that decision. Waste-image datasets provide useful starting points \cite{ref1,ref2}, but students also need an explanation of the evidence, its limits and the next practical step.''',

'SmartRecycle AR, displayed as': r'''SmartRecycle AR, displayed as \emph{The Recycle App}, brings those explanations into an Android learning interface. A captured image leads to material and waste-type guidance, reduce, reuse and recycle suggestions, practice activities, and a newly generated 3D model. Students can inspect the model alongside the lesson. Geometry is created for the photographed item rather than selected from a predefined asset library. Material guides and practice also remain available offline.''',

'The contributions are an': r'''We contribute a workflow that links identification evidence to a lesson, a checked route from image analysis through a part plan to a stored Blender-generated GLB, and an evaluation of actual app outputs. A separately trained classifier provides additional experimental evidence. The contribution lies in integrating and examining these components; a new recognition algorithm or improved learning outcome is not claimed.''',

'The project survey covers': r'''The 45-paper survey connects waste recognition, educational AR and image-guided modeling. Waste-image classification and contextual litter detection address related but distinct tasks \cite{ref1,ref2}. Work on visual hallucination adds a caution: a plausible description need not be supported by the image \cite{ref28}. Educational AR reviews discuss adoption, learning and implementation conditions \cite{ref3,ref4,ref5,ref6,ref7,ref8,ref9}, while AI-assisted frameworks explore how feedback and interactive lessons might be brought together \cite{ref10,ref11,ref12,ref13}.''',

'Mixed-reality reading interfaces': r'''Mixed-reality reading interfaces and multimodal assistants offer useful interaction ideas, although their results do not establish waste-classification performance \cite{ref24,ref25,ref26,ref27,ref31}. Sustainability reviews describe varied interventions and gaps in evaluation \cite{ref14,ref15,ref16,ref17,ref36,ref37,ref40}. Classroom studies report environmental or science learning in their own settings \cite{ref18,ref19,ref20,ref21,ref22,ref34,ref35,ref41}. Recycling feedback, serious games and gamification also inform the learning activities \cite{ref32,ref33,ref23,ref38,ref39,ref42}. Those findings are encouraging, but a classroom study would be needed before attributing similar gains to this app.''',

'Language-driven procedural modeling': r'''Language-driven procedural modeling and vision-language editing suggest ways to turn an analysis into geometry. Single-image reconstruction takes a different route to the same broad modeling problem \cite{ref29,ref45,ref43,ref44}. Rendering alone, however, does not provide the tracking needed for AR registration \cite{ref30}. We therefore treat identification, software operation and model display as separate aspects of the implementation, each requiring its own evidence.''',

'Figure~\\ref{fig:flow} summarizes': r'''Figure~\ref{fig:flow} traces the route from capture to lesson. React, Three.js and Capacitor form the Android interface, while FastAPI and Blender 4.5 LTS run on a Windows host. Before upload, each capture is aligned with the visible camera frame, resized to a maximum of 1536 pixels on its longest side and compressed. Optional photographs can show other sides of the same item. These steps prepare the input; they do not segment the object or track it continuously.''',

'A structured vision response': r'''The vision response records an identity, category, materials, visible clues, uncertainty, electronic features and a plan of named geometry parts. When evidence is insufficient or confidence is low, an identity gate asks for another view. An electronic-device identification needs supported device features or explicit confirmation. Hints and confirmations are kept separate from visual observations. There is a limit here: the observations are themselves AI-generated. The gate checks consistency, but cannot prove that the description is correct.''',

'After identification passes': r'''Once identification passes, a second request uses the analysis and original images to generate Blender \texttt{bpy} code. Configured Reka, Groq and Gemini services allow fallback for selected connection, quota, availability and malformed-response failures. API keys stay on the backend. Generated scripts may build primitives, curves or custom meshes, but cannot retrieve predefined models or external textures. Static checks restrict imports, operators, built-ins and loop bounds. Execution then uses a Windows AppContainer without network capability; a Job Object limits memory, runtime and process count. Up to three validated candidates can address syntax, runtime or missing-part errors.''',

'A trusted wrapper checks': r'''A trusted wrapper checks for finite geometry, mesh presence, normals, materials and planned part names. It centers the object and enforces limits of 30,000 triangles and 15 MiB per GLB. Passing these checks does not guarantee a good likeness. A mesh can have the expected name yet the wrong shape or proportions. Captures, analyses, scripts, export metrics and GLBs are saved for each job, and completed models can be accessed again through the app.''',

'The lesson separates Overview': r'''The lesson has directly accessible sections for Overview, Waste type, The 3 Rs, 3D/AR and Practice. Material categories are Plastic, Paper/Cardboard, Glass, Metal, Organic, Electronics, Mixed Materials and Unknown. Separate fields describe biodegradability, compostability, recovery and special handling. These properties overlap. A biodegradable item is not necessarily home-compostable; a non-biodegradable item may still be recyclable. If identity remains uncertain, the app keeps the relevant properties unknown and qualifies disposal advice with local-rule limitations.''',

'The guide and camera-overlay': r'''Figure~\ref{fig:learning-view} pairs the waste-type guide with a camera-overlay example. Students can rotate and zoom the generated GLB, but the displayed overlay is not anchored to a detected surface or calibrated to physical scale. New generation uses USB and Android Debug Bridge reverse forwarding from phone port 18000 to host port 8000. The host needs internet access for AI requests. Python and Blender run there, not inside the APK; offline guides and practice do not depend on generation services.''',

'TrashNet provides': r'''TrashNet contains 2,527 images in six source classes \cite{ref1}. We excluded all six files in three identical-pixel pairs with conflicting labels, leaving 2,521 images before splitting. Twenty near-image pairs were grouped using pHash distance at most four and dHash distance at most six. A shuffled, stratified 20-fold group assignment with seed 2026 allocated folds 0--2 to test, 3--5 to validation and 6--19 to training. Table~\ref{tab:data} gives the class counts. No paths, decoded pixels or identified hash groups cross the partitions. Physical-object identities are unavailable, so this audit cannot establish object-level separation.''',

'The direct test, collected': r'''For the direct test on 26--27 October 2026, we ran the app's existing image decoding, analysis prompt, response schema, provider fallback and identity gate, stopping before Blender. Requests supplied no reference label, filename, hint, municipality or device confirmation. We fixed the category mapping before predictions: cardboard and paper became Paper, while Plastic, Metal and Glass mapped directly. Trash had no single corresponding app category. All 21 trash images were processed and saved for diagnostic review, leaving 357 requests with scorable reference labels.''',

'Unknown outputs and unmatched': r'''Unknown responses, unmatched categories and provider failures count as non-matches in the primary result. Failed images were not retried for a more favorable answer; after an outage, testing resumed with unattempted images. The first 50 outputs were collected serially. Two brief two-worker batches were followed by serial execution and bounded outage backoff. We retained every received outcome and returned model identifier. The run thus evaluates the recorded provider mixture, not a controlled comparison of providers or availability. Hash checks confirmed that 94 app source/configuration files remained unchanged.''',

'A separate MobileNetV3-Small': r'''To provide a separate trained-model result, we adapted MobileNetV3-Small \cite{mobilenetv3} from official ImageNet-1K weights to six TrashNet classes. It is not deployed in the app. Training used 1,764 images and checkpoint selection used 379 validation images. Seeds 2026, 42 and 7 shared a fixed split; 2026 was designated the primary run in advance. Each run completed 18 epochs, with the backbone frozen for three epochs before full fine-tuning. AdamW used head and backbone learning rates of $10^{-3}$ and $3\times10^{-4}$, respectively, weight decay $10^{-4}$, batch size 32 and a cosine fine-tuning schedule. Training-frequency-weighted cross-entropy addressed class imbalance.''',

'Training-only augmentation uses': r'''Only training images received random $224\times224$ crops, flips, rotations up to $15^{\circ}$ and mild color jitter. Validation and test images used resize-to-256, center cropping and ImageNet normalization. We selected checkpoints by validation macro F1, resolving ties with lower validation cross-entropy. Early stopping allowed six non-improving fine-tuning epochs, and all checkpoints were frozen before testing. Comparators were a training-majority predictor and balanced logistic regression ($C=1$) on standardized frozen ImageNet features, fitted only on training examples.''',

'Training uses Python': r'''The training environment used Python 3.13.7, PyTorch 2.8.0, TorchVision 0.23.0 and an NVIDIA RTX 3050 Laptop GPU with 4 GiB memory. Selected checkpoints occupy about 6.2 MB each. Split manifests, configurations, epoch histories, checkpoint selections and test predictions were retained. The app evaluation separately preserves raw responses and the fixed category mapping.''',

'For mapped app requests': r'''For the mapped app requests, $N=357$, $V$ is the number of valid analyses and $C$ is the number of label matches. Agreement is reported as both $C/N$ and $C/V$. Per-class F1 and macro F1 are calculated as''',

'Here $K=4$': r'''We use $K=4$ reference classes for the app and $K=6$ for the classifier, assigning zero to undefined ratios. In the app metrics, Unknown, other categories and API failures contribute false negatives. Macro precision, macro recall and support-weighted F1 use the same reference supports. The 95\% agreement interval comes from 2,000 percentile bootstrap resamples of test hash groups, with seed 20261026. Variation across training seeds is reported separately.''',

'All 378 images are attempted': r'''The app attempted all 378 images, returning 368 valid analyses and ten provider failures. Within the mapped subset, 314 labels matched out of 357 requests, or 87.96\%; among the 347 valid responses, agreement was 90.49\%. Table~\ref{tab:app} keeps all 357 reference supports in its class metrics. Macro precision, recall and F1 were 0.974, 0.891 and 0.930, and weighted F1 was 0.926. The primary agreement interval was [84.49, 91.29]\%. These scores describe agreement with mapped material labels. They do not establish whether every disposal recommendation is correct.''',

'Figure~\\ref{fig:app} accounts': r'''Figure~\ref{fig:app} shows where the mapped outcomes went: 314 matches, seven cross-material predictions, 14 Composite responses, 12 Unknown responses and ten API failures. Cells contain counts; colors are normalized within each reference class. Metal had the highest recall and Paper the lowest. Paper precision reached 1.000 because no other mapped class was predicted as Paper, although some paper images were missed. The accompanying examples are the first two fixed test inputs. One disagrees with the mapped label and one matches, avoiding a display of successes alone.''',

'A clear-answer subset requires': r'''We also examined valid responses that named a category other than Unknown and did not request another view. This clear-answer subset covered 318/347 valid analyses (91.64\%), or 89.08\% of all mapped requests, with agreement of 303/318 (95.28\%). The higher score comes with reduced coverage. It should not replace the primary result or be read as calibrated confidence or Blender completion. All 21 diagnostic trash images produced valid analyses, but their source label cannot determine an app material category. Assigning reference labels from the predictions would make the assessment circular.''',

'Valid outputs come from': r'''Groq \texttt{qwen/qwen3.8-27b} supplied 30 valid outputs and Gemini \texttt{gemini-3.5-flash-lite} supplied 338. Reka returned no valid analysis in this run. The saved fallback records include access rejection, quota/rate limits and 503 responses. This records what happened during testing, rather than promising current provider availability. A separate script reproduces the evidence gate, verifies cohort hashes and recomputes the metrics from the saved records.''',

'The auxiliary six-class model': r'''The primary auxiliary classifier matched 348/378 test labels, achieving 92.06\% accuracy and macro F1 of 0.903. Table~\ref{tab:training} includes all training seeds and both comparators. Across seeds, mean accuracy was 91.98\% with sample standard deviation of 0.15 percentage points; mean macro F1 was $0.907\pm0.008$. These runs reused the same test images. They are not three independent datasets, and their six-class scores are not directly comparable with the app's mapped four-category result.''',

'The validation and loss curves': r'''In Fig.~\ref{fig:training}, stars mark the selected checkpoints at epochs 13, 17 and 13. The dotted line separates the three frozen-backbone epochs from fine-tuning. Primary validation macro F1 reached 0.880 at the selected epoch 13. We plot unweighted cross-entropy for loss comparison, even though training gradients use class weights. Test results played no part in selecting checkpoints.''',

'Functional verification recorded': r'''Software checks recorded 45 passing backend tests and 15 frontend utility tests. Retained Blender smoke checks exercised export and selected missing-part or faceless-mesh rejections; phone views demonstrated display of stored GLBs. These are useful checks of selected functions. They do not count correctly identified physical objects or measure the visual fidelity of a reconstruction.''',

'The public-data test covers': r'''The public-data test covers four mapped materials, leaving the app's other learning categories outside the scored evaluation. Coated packaging may reasonably conflict with a single-material source label, but we did not independently relabel the images. The test cohort was withheld from local classifier training; its possible presence in remote-provider pretraining is unknown. Hash grouping also cannot prove physical-object separation, and simple dataset backgrounds differ from student camera scenes. The bootstrap interval applies to this cohort. Provider mixing and outage backoff further limit any comparison of providers or availability.''',

'Neither experiment validates': r'''Neither experiment establishes performance for Electronics, Organic or Composite, exact product names, biodegradability or local disposal rules. Nor do camera-overlay screenshots demonstrate 6-DoF tracking or physical scale. Geometry quality, generation success across representative objects, phone frame time and learning gains remain unmeasured. A stronger evaluation would combine independently labeled phone captures across all categories with geometric references and classroom pre/post and retention assessments.''',

'SmartRecycle AR combines': r'''SmartRecycle AR brings material explanations, overlapping waste-type guidance, checked procedural modeling and learning activities into one app without predefined object assets. Its identification stage matched 314/357 mapped labels with failures included (87.96\%). A separate trained classifier adds six-class evidence without being presented as the app's deployed model. Saved records make these results inspectable. Broader category testing, measured geometric fidelity and classroom evaluation are still needed before making stronger claims about recognition or learning.''',

'The authors thank Niha K': r'''We thank Niha K for supervising the project and for feedback on the waste-type learning section.''',
}

lines = original.splitlines()
changes = []
for prefix, revised in revisions.items():
    matches = [i for i, line in enumerate(lines) if line.startswith(prefix)]
    assert len(matches) == 1, (prefix, matches)
    index = matches[0]
    changes.append({'line': index + 1, 'before_words': len(lines[index].split()),
                    'after_words': len(revised.split())})
    lines[index] = revised
updated = '\n'.join(lines) + '\n'

# Keep missing-value cells typographically distinct from prose punctuation.
before_bib, bibliography = updated.split(r'\begin{thebibliography}{46}', 1)
before_bib = before_bib.replace(' & ---', ' & n/a').replace('--- &', 'n/a &')
before_bib = before_bib.replace(r'\IEEEtriggeratref{40}', r'\IEEEtriggeratref{38}')
assert '\u2014' not in before_bib and '---' not in before_bib
updated = before_bib + r'\begin{thebibliography}{46}' + bibliography
assert bibliography == original.split(r'\begin{thebibliography}{46}', 1)[1]
assert re.findall(r'\\cite\{[^}]+\}', updated) == re.findall(r'\\cite\{[^}]+\}', original)
assert re.findall(r'\\begin\{equation\}(.*?)\\end\{equation\}', updated, re.S) == re.findall(r'\\begin\{equation\}(.*?)\\end\{equation\}', original, re.S)
assert len(changes) == 32
(PROJECT / 'main.tex').write_text(updated, encoding='utf8')
(PROJECT / 'README.md').write_text('''# Revised six-page IEEE manuscript

The prose has been revised throughout for natural academic flow and clearer explanations.
Compile main.tex with pdfLaTeX twice, Tectonic, or Overleaf. Keep images/ beside it.
The IEEE double-column format, four figures, three tables, measured findings,
45 survey references and the additional MobileNetV3 citation are retained.
The metal-category 3D image remains removed. No branded-product case study is included.
Figures and tables are explained in the running text; their captions remain short.
App identification and the auxiliary trained classifier remain separate experiments.
The bibliography preserves published titles and attribution rather than paraphrasing them.
No app source, raw prediction, dataset, API configuration or model weight is changed.
''', encoding='utf8')
audit = {'revised_prose_paragraphs': len(changes), 'paragraph_word_counts': changes,
         'baseline_source_sha256': hashlib.sha256(original.encode()).hexdigest(),
         'revised_source_sha256': hashlib.sha256(updated.encode()).hexdigest(),
         'bibliography_preserved_verbatim': True, 'citation_sequence_preserved': True,
         'equation_preserved': True, 'no_em_dash_in_authored_prose': True}
(PROJECT / 'writing_revision.json').write_text(json.dumps(audit, indent=2) + '\n', encoding='utf8')
print(json.dumps({'paragraphs_revised': len(changes), 'before_prose_words': sum(c['before_words'] for c in changes),
                  'after_prose_words': sum(c['after_words'] for c in changes)}, indent=2))
