"""Independent, reproducible transfer-learning experiment; never imports the app."""
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parent
os.environ.setdefault('TORCH_HOME', str(ROOT / 'cache/torch'))
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG', ':4096:8')
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
import platform
import random
import time

import numpy as np
from PIL import Image, ImageOps
import sklearn
from sklearn.metrics import accuracy_score, balanced_accuracy_score, classification_report, confusion_matrix, f1_score, log_loss, matthews_corrcoef
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
import torch
from torch import nn
from torch.nn import functional as F
from torch.utils.data import Dataset, DataLoader
import torchvision
from torchvision.models import mobilenet_v3_small, MobileNet_V3_Small_Weights
from torchvision import transforms as T

PROTOCOL = json.loads((ROOT / 'protocol.json').read_text())
CLASSES = PROTOCOL['classes']
RUNS = ROOT / 'runs'
RUNS.mkdir(exist_ok=True)
DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
torch.set_num_threads(4)
torch.backends.cudnn.deterministic = True
torch.backends.cudnn.benchmark = False
torch.backends.cuda.matmul.allow_tf32 = False
torch.use_deterministic_algorithms(True, warn_only=True)
WEIGHTS = MobileNet_V3_Small_Weights.IMAGENET1K_V1
EVAL_TRANSFORM = WEIGHTS.transforms()

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def read_rows(split):
    with (ROOT / 'data/manifest.csv').open(newline='') as stream:
        return [row for row in csv.DictReader(stream) if row['split'] == split]

class Images(Dataset):
    def __init__(self, split, training=False):
        self.rows = read_rows(split)
        self.transform = T.Compose([
            T.RandomResizedCrop(224, scale=(0.65, 1.0)), T.RandomHorizontalFlip(),
            T.RandomRotation(15), T.ColorJitter(0.15, 0.15, 0.15, 0.02),
            T.ToTensor(), T.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
        ]) if training else EVAL_TRANSFORM
    def __len__(self):
        return len(self.rows)
    def __getitem__(self, index):
        row = self.rows[index]
        with Image.open(ROOT / row['path']) as image:
            tensor = self.transform(ImageOps.exif_transpose(image).convert('RGB'))
        return tensor, int(row['label'])

def loader(split, training=False, seed=2026):
    generator = torch.Generator().manual_seed(seed)
    return DataLoader(Images(split, training), batch_size=PROTOCOL['batch_size'],
                      shuffle=training, num_workers=0, pin_memory=DEVICE.type == 'cuda', generator=generator)

def create_model(pretrained=True):
    model = mobilenet_v3_small(weights=WEIGHTS if pretrained else None)
    model.classifier[3] = nn.Linear(model.classifier[3].in_features, len(CLASSES))
    return model.to(DEVICE)

def prediction(model, batches):
    model.eval()
    ys, probabilities, total_loss = [], [], 0.0
    with torch.inference_mode():
        for images, labels in batches:
            images, labels = images.to(DEVICE), labels.to(DEVICE)
            logits = model(images)
            total_loss += F.cross_entropy(logits, labels, reduction='sum').item()
            ys.extend(labels.cpu().numpy())
            probabilities.append(logits.softmax(1).cpu().numpy())
    y, p = np.asarray(ys), np.concatenate(probabilities)
    return y, p, total_loss / len(y)

def seed_everything(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if DEVICE.type == 'cuda':
        torch.cuda.manual_seed_all(seed)

def train_seed(seed):
    folder = RUNS / f'seed_{seed}'
    if (folder / 'training_complete.json').exists():
        print('Already trained:', seed, flush=True)
        return
    if (folder / 'history.csv').exists():
        raise RuntimeError(f'Partial run exists: {folder}. Preserve it and use a fresh run directory before restarting.')
    folder.mkdir(exist_ok=True)
    seed_everything(seed)
    model = create_model()
    train = loader('train', True, seed)
    validation = loader('validation')
    counts = np.bincount([int(r['label']) for r in train.dataset.rows], minlength=len(CLASSES))
    assert np.all(counts > 0)
    class_weights = torch.tensor(len(train.dataset) / (len(CLASSES) * counts), dtype=torch.float32, device=DEVICE)
    for param in model.features.parameters():
        param.requires_grad = False
    optimizer = torch.optim.AdamW(model.classifier.parameters(), lr=0.001, weight_decay=0.0001)
    scaler = torch.amp.GradScaler('cuda', enabled=DEVICE.type == 'cuda')
    best_score, best_loss, best_epoch = -1.0, float('inf'), -1
    stale, history, started = 0, [], time.perf_counter()
    scheduler = None
    for epoch in range(PROTOCOL['epochs']):
        phase = 'head' if epoch < PROTOCOL['head_only_epochs'] else 'fine_tune'
        if epoch == PROTOCOL['head_only_epochs']:
            for param in model.features.parameters():
                param.requires_grad = True
            optimizer = torch.optim.AdamW([
                {'params': model.features.parameters(), 'lr': 0.0003},
                {'params': model.classifier.parameters(), 'lr': 0.001},
            ], weight_decay=0.0001)
            scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=PROTOCOL['epochs'] - epoch)
            stale = 0
        model.train()
        if phase == 'head':
            model.features.eval()
        loss_total, weighted_total, weights_total, correct, number = 0.0, 0.0, 0.0, 0, 0
        epoch_started = time.perf_counter()
        for images, labels in train:
            images, labels = images.to(DEVICE, non_blocking=True), labels.to(DEVICE, non_blocking=True)
            optimizer.zero_grad(set_to_none=True)
            with torch.autocast(device_type=DEVICE.type, enabled=DEVICE.type == 'cuda'):
                logits = model(images)
                per_sample = F.cross_entropy(logits.float(), labels, reduction='none')
                sample_weights = class_weights[labels]
                loss = (per_sample * sample_weights).sum() / sample_weights.sum()
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
            loss_total += per_sample.detach().sum().item()
            weighted_total += (per_sample.detach() * sample_weights).sum().item()
            weights_total += sample_weights.sum().item()
            correct += (logits.argmax(1) == labels).sum().item()
            number += labels.numel()
        y, p, validation_loss = prediction(model, validation)
        validation_f1 = f1_score(y, p.argmax(1), labels=list(range(6)), average='macro', zero_division=0)
        record = {'epoch': epoch + 1, 'phase': phase, 'train_loss': loss_total / number,
                  'train_weighted_loss': weighted_total / weights_total, 'train_accuracy': correct / number,
                  'validation_loss': validation_loss, 'validation_accuracy': accuracy_score(y, p.argmax(1)),
                  'validation_macro_f1': validation_f1, 'seconds': time.perf_counter() - epoch_started}
        history.append(record)
        improved = validation_f1 > best_score + 1e-8 or (abs(validation_f1 - best_score) <= 1e-8 and validation_loss < best_loss)
        if improved:
            best_score, best_loss, best_epoch, stale = validation_f1, validation_loss, epoch + 1, 0
            torch.save({'state_dict': {k: v.cpu() for k, v in model.state_dict().items()},
                        'seed': seed, 'classes': CLASSES, 'selected_epoch': best_epoch,
                        'validation_macro_f1': best_score, 'validation_loss': best_loss,
                        'manifest_sha256': sha(ROOT / 'data/manifest.csv'),
                        'protocol_sha256': sha(ROOT / 'protocol.json')}, folder / 'best_model.pt')
        elif phase == 'fine_tune':
            stale += 1
        with (folder / 'history.csv').open('w', newline='') as output:
            writer = csv.DictWriter(output, fieldnames=list(record))
            writer.writeheader()
            writer.writerows(history)
        print(f"seed={seed} epoch={epoch+1:02d}/{PROTOCOL['epochs']} {phase} "
              f"train_acc={record['train_accuracy']:.4f} val_acc={record['validation_accuracy']:.4f} "
              f"val_macroF1={validation_f1:.4f} best={best_epoch} sec={record['seconds']:.1f}", flush=True)
        if scheduler:
            scheduler.step()
        if phase == 'fine_tune' and stale >= 6:
            break
    result = {'seed': seed, 'selected_epoch': best_epoch, 'best_validation_macro_f1': best_score,
              'epochs_completed': len(history), 'seconds': time.perf_counter() - started,
              'checkpoint_sha256': sha(folder / 'best_model.pt'), 'test_used': False}
    (folder / 'training_complete.json').write_text(json.dumps(result, indent=2))
    del model, optimizer, train, validation
    if DEVICE.type == 'cuda':
        torch.cuda.empty_cache()

def metrics(y, p):
    pred = p.argmax(1)
    return {'accuracy': accuracy_score(y, pred), 'balanced_accuracy': balanced_accuracy_score(y, pred),
            'macro_f1': f1_score(y, pred, average='macro', zero_division=0),
            'weighted_f1': f1_score(y, pred, average='weighted', zero_division=0),
            'mcc': matthews_corrcoef(y, pred), 'log_loss': log_loss(y, p, labels=list(range(6))),
            'correct': int((y == pred).sum()), 'n': len(y),
            'classification_report': classification_report(y, pred, labels=list(range(6)), target_names=CLASSES, output_dict=True, zero_division=0),
            'confusion_matrix': confusion_matrix(y, pred, labels=list(range(6))).tolist()}

def frozen_features(backbone, split):
    features, ys = [], []
    backbone.eval()
    with torch.inference_mode():
        for images, y in loader(split):
            features.append(backbone.avgpool(backbone.features(images.to(DEVICE))).flatten(1).cpu().numpy())
            ys.extend(y.numpy())
    return np.concatenate(features), np.asarray(ys)

def bootstrap(y, pred, groups):
    unique = np.unique(groups)
    matrices = np.array([confusion_matrix(y[groups == g], pred[groups == g], labels=list(range(6))) for g in unique])
    rng = np.random.default_rng(901)
    accuracies, fs = [], []
    for _ in range(2000):
        matrix = matrices[rng.integers(0, len(unique), len(unique))].sum(0)
        tp = matrix.diagonal()
        denom = matrix.sum(0) + matrix.sum(1)
        fs.append(np.divide(2 * tp, denom, out=np.zeros(6, dtype=float), where=denom != 0).mean())
        accuracies.append(tp.sum() / matrix.sum())
    return {'method': '2000 test-group bootstrap replicates; percentile 95% interval; seed 901',
            'accuracy': np.quantile(accuracies, [.025, .975]).tolist(), 'macro_f1': np.quantile(fs, [.025, .975]).tolist(),
            'test_groups': len(unique)}

def evaluate():
    if (RUNS / 'test_evaluation.json').exists():
        raise RuntimeError('Test evaluation already exists. Use its saved predictions; do not select new settings on test results.')
    for seed in PROTOCOL['training_seeds']:
        assert (RUNS / f'seed_{seed}/training_complete.json').exists(), 'Train all seeds before opening the test set.'
    test_loader = loader('test')
    truth_rows = test_loader.dataset.rows
    result = {'evaluated_at': datetime.now(timezone.utc).isoformat(), 'classes': CLASSES,
              'protocol_sha256': sha(ROOT / 'protocol.json'), 'manifest_sha256': sha(ROOT / 'data/manifest.csv'),
              'models': {}, 'primary_seed': PROTOCOL['primary_seed']}
    for seed in PROTOCOL['training_seeds']:
        checkpoint = torch.load(RUNS / f'seed_{seed}/best_model.pt', map_location='cpu', weights_only=True)
        assert checkpoint['manifest_sha256'] == result['manifest_sha256']
        model = create_model(False)
        model.load_state_dict(checkpoint['state_dict'])
        y, p, _ = prediction(model, test_loader)
        key = f'mobilenet_seed_{seed}'
        result['models'][key] = metrics(y, p)
        np.savez_compressed(RUNS / f'{key}_predictions.npz', y_true=y, probabilities=p)
        with (RUNS / f'{key}_predictions.csv').open('w', newline='') as output:
            writer = csv.writer(output)
            writer.writerow(['path', 'group_id', 'true_class', 'predicted_class', 'confidence'] + ['p_' + c for c in CLASSES])
            for row, target, probability in zip(truth_rows, y, p):
                writer.writerow([row['path'], row['group_id'], CLASSES[target], CLASSES[probability.argmax()], float(probability.max())] + probability.tolist())
        if seed == PROTOCOL['primary_seed']:
            result['primary_confidence_intervals'] = bootstrap(y, p.argmax(1), np.array([r['group_id'] for r in truth_rows]))
        del model
        print('TEST', key, 'accuracy', result['models'][key]['accuracy'], 'macro_F1', result['models'][key]['macro_f1'], flush=True)
    frozen = mobilenet_v3_small(weights=WEIGHTS).to(DEVICE)
    train_x, train_y = frozen_features(frozen, 'train')
    # The baseline is fit on training examples only. C and balancing were fixed
    # before test evaluation; neither validation nor test is used for fitting.
    logistic = make_pipeline(StandardScaler(), LogisticRegression(C=1, class_weight='balanced', max_iter=2000, random_state=2026))
    logistic.fit(train_x, train_y)
    test_x, test_y = frozen_features(frozen, 'test')
    p_lr = logistic.predict_proba(test_x)
    result['models']['frozen_feature_logistic'] = metrics(test_y, p_lr)
    np.savez_compressed(RUNS / 'frozen_feature_logistic_predictions.npz', y_true=test_y, probabilities=p_lr)
    # Portable numeric baseline parameters avoid a pickled sklearn estimator.
    np.savez_compressed(RUNS / 'frozen_feature_logistic_parameters.npz', mean=logistic[0].mean_, scale=logistic[0].scale_,
                        coef=logistic[1].coef_, intercept=logistic[1].intercept_, classes=logistic[1].classes_)
    majority_class = int(np.bincount(train_y, minlength=6).argmax())
    majority = np.zeros((len(test_y), 6))
    majority[:, majority_class] = 1
    result['models']['train_majority'] = metrics(test_y, majority)
    result['train_majority_class'] = CLASSES[majority_class]
    result['seed_summary'] = {}
    for metric in ['accuracy', 'macro_f1', 'weighted_f1', 'balanced_accuracy', 'mcc']:
        values = [result['models'][f'mobilenet_seed_{seed}'][metric] for seed in PROTOCOL['training_seeds']]
        result['seed_summary'][metric] = {'mean': float(np.mean(values)), 'sample_sd': float(np.std(values, ddof=1)), 'values': values}
    (RUNS / 'test_evaluation.json').write_text(json.dumps(result, indent=2))
    print(json.dumps({k: {m: v[m] for m in ['accuracy', 'macro_f1', 'n']} for k, v in result['models'].items()}, indent=2), flush=True)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=['train', 'evaluate'])
    args = parser.parse_args()
    environment = {'python': platform.python_version(), 'torch': torch.__version__, 'torchvision': torchvision.__version__,
                   'sklearn': sklearn.__version__, 'numpy': np.__version__, 'pillow': Image.__version__, 'device': str(DEVICE),
                   'gpu': torch.cuda.get_device_name(0) if DEVICE.type == 'cuda' else None,
                   'cuda': torch.version.cuda, 'threads': torch.get_num_threads(),
                   'protocol_sha256': sha(ROOT / 'protocol.json'), 'manifest_sha256': sha(ROOT / 'data/manifest.csv')}
    if args.command == 'train':
        (RUNS / 'environment.json').write_text(json.dumps(environment, indent=2))
        print(json.dumps(environment), flush=True)
        for seed in PROTOCOL['training_seeds']:
            train_seed(seed)
    else:
        evaluate()

if __name__ == '__main__':
    main()
