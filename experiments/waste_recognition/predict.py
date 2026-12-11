"""Research-only image prediction; does not connect to or alter the Android app."""
from pathlib import Path
import argparse
import json
from PIL import Image, ImageOps
import torch
from torch import nn
from torchvision.models import mobilenet_v3_small, MobileNet_V3_Small_Weights

ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument('image', type=Path)
parser.add_argument('--checkpoint', type=Path, default=ROOT / 'runs/seed_2026/best_model.pt')
args = parser.parse_args()
checkpoint = torch.load(args.checkpoint, map_location='cpu', weights_only=True)
classes = checkpoint['classes']
model = mobilenet_v3_small(weights=None)
model.classifier[3] = nn.Linear(model.classifier[3].in_features, len(classes))
model.load_state_dict(checkpoint['state_dict'])
model.eval()
with Image.open(args.image) as im:
    image = MobileNet_V3_Small_Weights.IMAGENET1K_V1.transforms()(ImageOps.exif_transpose(im).convert('RGB')).unsqueeze(0)
with torch.inference_mode():
    values = model(image).softmax(1)[0].numpy()
print(json.dumps({'research_only': True, 'image': str(args.image), 'closed_set_prediction': classes[int(values.argmax())],
                  'softmax_scores': {c: float(v) for c,v in zip(classes, values)},
                  'note': 'Six material classes only; no product identity, electronics, unknown detection or disposal validation. This classifier is not installed in the app.'}, indent=2))
