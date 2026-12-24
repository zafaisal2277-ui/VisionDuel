"""Shared CPU inference for the experiment and web service."""
from pathlib import Path
import torch
import timm
from torchvision import transforms as T
from torchvision.models import ResNet18_Weights
from safetensors.torch import load_file
from PIL import ImageOps

ROOT = Path(__file__).resolve().parent
LABELS = ResNet18_Weights.DEFAULT.meta['categories']  # index names only
SPECS = {'RepViT':'repvit_m1_0.dist_450e_in1k','SHViT':'shvit_s3.in1k'}
preprocess = T.Compose([T.Resize(256, interpolation=T.InterpolationMode.BICUBIC),
                        T.CenterCrop(224), T.ToTensor(),
                        T.Normalize([.485,.456,.406],[.229,.224,.225])])

def tensor(image):
    return preprocess(ImageOps.exif_transpose(image).convert('RGB')).unsqueeze(0)

def load_models():
    torch.set_num_threads(1)
    models = {}
    for name, spec in SPECS.items():
        net = timm.create_model(spec, pretrained=False)
        net.load_state_dict(load_file(ROOT/'models'/(spec+'.safetensors')))
        models[name] = net.eval()
    return models

@torch.inference_mode()
def classify(models,x):
    output = {}
    for name,net in models.items():
        values, indices = net(x)[0].softmax(0).topk(5)
        output[name] = [dict(id=i,label=LABELS[i],score=v)
                        for i,v in zip(indices.tolist(),values.tolist())]
    return output
