"""Create publication plots and CSV tables from actual saved predictions only."""
from pathlib import Path
import csv
import hashlib
import json
import textwrap

import numpy as np
import pandas as pd
from PIL import Image, ImageOps
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.metrics import precision_recall_curve, average_precision_score

ROOT = Path(__file__).resolve().parent
FIGURES = ROOT / 'figures'
TABLES = ROOT / 'tables'
FIGURES.mkdir(exist_ok=True)
TABLES.mkdir(exist_ok=True)
protocol = json.loads((ROOT / 'protocol.json').read_text())
data = json.loads((ROOT / 'data/summary.json').read_text())
results = json.loads((ROOT / 'runs/test_evaluation.json').read_text())
classes = results['classes']
names = [c.capitalize() for c in classes]
primary = results['models'][f"mobilenet_seed_{results['primary_seed']}"]
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 8, 'axes.labelsize': 8,
                     'axes.titlesize': 9, 'legend.fontsize': 7, 'xtick.labelsize': 7,
                     'ytick.labelsize': 7, 'pdf.fonttype': 42, 'ps.fonttype': 42,
                     'axes.spines.top': False, 'axes.spines.right': False})
colors = ['#24604a', '#417da0', '#c38332']
created = []

def save(fig, name):
    for suffix in ['pdf', 'png']:
        path = FIGURES / f'{name}.{suffix}'
        fig.savefig(path, dpi=300, bbox_inches='tight', facecolor='white')
        created.append(path)
    plt.close(fig)

fig, ax = plt.subplots(figsize=(3.6, 2.45), layout='constrained')
y = np.arange(6)
for index, split in enumerate(['train', 'validation', 'test']):
    counts = [data['split_counts'][split][c] for c in classes]
    ax.barh(y + (index - 1) * .23, counts, height=.21, color=colors[index], label=f'{split.capitalize()} (n={sum(counts)})')
ax.set_yticks(y, names)
ax.invert_yaxis()
ax.set_xlabel('Number of images')
ax.legend(loc='lower right', frameon=False)
ax.set_title('Frozen group-aware dataset split')
save(fig, 'dataset_split')

histories = {seed: pd.read_csv(ROOT / f'runs/seed_{seed}/history.csv') for seed in protocol['training_seeds']}
fig, axes = plt.subplots(2, 1, figsize=(3.6, 3.7), layout='constrained', sharex=True)
for index, (seed, history) in enumerate(histories.items()):
    axes[0].plot(history.epoch, history.validation_macro_f1, marker='o', markersize=2.5, linewidth=1.1,
                 color=colors[index], label=f'Validation F1: seed {seed}')
    chosen = json.loads((ROOT / f'runs/seed_{seed}/training_complete.json').read_text())['selected_epoch']
    row = history.loc[history.epoch == chosen].iloc[0]
    axes[0].scatter([chosen], [row.validation_macro_f1], marker='*', s=55, color=colors[index], edgecolors='black', linewidths=.3, zorder=5)
primary_history = histories[protocol['primary_seed']]
axes[0].set_ylabel('Macro F1')
axes[0].set_ylim(0, 1)
axes[0].legend(loc='lower right', frameon=False)
axes[0].set_title('(a) Validation model selection')
axes[1].plot(primary_history.epoch, primary_history.train_loss, color=colors[0], label='Training CE (primary run)')
axes[1].plot(primary_history.epoch, primary_history.validation_loss, color=colors[1], label='Validation CE (primary run)')
axes[1].set_xlabel('Epoch')
axes[1].set_ylabel('Unweighted cross-entropy')
axes[1].legend(frameon=False)
axes[1].set_title('(b) Learning curves; test data not used')
for ax in axes:
    ax.axvline(3.5, color='#777777', linestyle=':', linewidth=.8)
    ax.set_xticks([1, 3, 6, 9, 12, 15, 18])
    ax.grid(axis='y', color='#eeeeee', linewidth=.5)
save(fig, 'learning_curves')

matrix = np.array(primary['confusion_matrix'])
recall = matrix / matrix.sum(1, keepdims=True)
fig, ax = plt.subplots(figsize=(3.75, 3.35), layout='constrained')
image = ax.imshow(recall, cmap='Blues', vmin=0, vmax=1)
for row in range(6):
    for column in range(6):
        ax.text(column, row, f'{matrix[row,column]}\n{100*recall[row,column]:.1f}%', ha='center', va='center',
                fontsize=7, color='white' if recall[row,column] > .55 else '#18313f')
ax.set_xticks(range(6), names, rotation=40, ha='right')
ax.set_yticks(range(6), [f'{n} ({matrix[i].sum()})' for i,n in enumerate(names)])
ax.set_xlabel('Predicted class')
ax.set_ylabel('Dataset label (support)')
ax.set_title(f"Primary run: {primary['correct']}/{primary['n']} correct")
fig.colorbar(image, ax=ax, fraction=.04, pad=.02, label='Within-class proportion')
save(fig, 'confusion_matrix')

fig, ax = plt.subplots(figsize=(3.6, 2.6), layout='constrained')
for index, metric in enumerate(['precision', 'recall', 'f1-score']):
    values = [primary['classification_report'][c][metric] for c in classes]
    ax.barh(y + (index - 1)*.23, values, height=.21, color=colors[index], label=metric.replace('-score', '').capitalize())
ax.set_yticks(y, names)
ax.invert_yaxis()
ax.set_xlim(0,1.05)
ax.set_xlabel('Test-set score')
ax.legend(loc='lower right', frameon=False)
ax.set_title('Per-class precision, recall and F1')
save(fig, 'per_class_metrics')

saved = np.load(ROOT / f"runs/mobilenet_seed_{results['primary_seed']}_predictions.npz")
truth, probabilities = saved['y_true'], saved['probabilities']
fig, ax = plt.subplots(figsize=(3.6, 2.8), layout='constrained')
for index, name in enumerate(names):
    precision, r, _ = precision_recall_curve(truth == index, probabilities[:,index])
    ap = average_precision_score(truth == index, probabilities[:,index])
    ax.plot(r, precision, linewidth=1, label=f'{name}: AP {ap:.3f}')
ax.set(xlim=(0,1.02), ylim=(0,1.02), xlabel='Recall', ylabel='Precision')
ax.legend(loc='lower left', frameon=False)
ax.set_title('One-vs-rest test precision-recall curves')
save(fig, 'precision_recall_curves')

report = primary['classification_report']
pd.DataFrame([{'class': c, **report[c]} for c in classes]).to_csv(TABLES/'per_class_metrics.csv', index=False)
pd.DataFrame(matrix, index=classes, columns=classes).to_csv(TABLES/'confusion_matrix.csv', index_label='true_class')
pd.DataFrame([{'model': k, **{m:v[m] for m in ['accuracy','balanced_accuracy','macro_f1','weighted_f1','mcc','correct','n']}}
              for k,v in results['models'].items()]).to_csv(TABLES/'model_comparison.csv', index=False)
pd.DataFrame([{'class': c, **{s: data['split_counts'][s][c] for s in ['train','validation','test']}} for c in classes]).to_csv(TABLES/'dataset_split.csv', index=False)

# Deterministic examples from the primary test predictions, never training data.
predictions = pd.read_csv(ROOT / f"runs/mobilenet_seed_{results['primary_seed']}_predictions.csv")
correct = predictions.loc[predictions.true_class == predictions.predicted_class]
mistakes = predictions.loc[predictions.true_class != predictions.predicted_class]
selected = []
for c in classes:
    candidates = correct.loc[correct.true_class == c].sort_values('path')
    if len(candidates):
        selected.append(candidates.iloc[0])
selected += [r for _,r in mistakes.sort_values('path').head(6).iterrows()]
fig, axes = plt.subplots(3, 4, figsize=(9, 6.6), layout='constrained')
for ax, (_, row) in zip(axes.flat, enumerate(selected)):
    with Image.open(ROOT / row['path']) as image:
        ax.imshow(ImageOps.exif_transpose(image).convert('RGB'))
    ok = row.true_class == row.predicted_class
    ax.set_title(f"Dataset label: {row.true_class}\nPredicted: {row.predicted_class} ({row.confidence:.2f})", fontsize=8,
                 color='#24604a' if ok else '#a2352e')
    ax.axis('off')
for ax in list(axes.flat)[len(selected):]:
    ax.axis('off')
fig.suptitle('Held-out test examples: one correct case per class, then first six errors by file path\nScores are softmax outputs, not calibrated probabilities of correctness.', fontsize=10)
save(fig, 'held_out_examples')
pd.DataFrame(selected).to_csv(TABLES/'displayed_test_examples.csv', index=False)

manifest = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in created}
(ROOT / 'figures/figure_hashes.json').write_text(json.dumps(manifest, indent=2))
print(json.dumps({'figures': len(created), 'primary_accuracy': primary['accuracy'], 'primary_macro_f1': primary['macro_f1']}, indent=2))
