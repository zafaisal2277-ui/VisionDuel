"""Check both public checkpoints without training, evaluating or publishing."""
from pathlib import Path
import hashlib
import urllib.request
import torch
import timm
from safetensors.torch import load_file

files = {
    'repvit_m1_0.dist_450e_in1k': '9350ed15b205ec9d4ebcde95333e8a9ad2ddda26510a358b57b81fd8a8fde055',
    'shvit_s3.in1k': '1d34510f19259c4ea7840e63fa4ed69d0160478c310eeb8bbd092c4e38ca41f1'
}
torch.set_num_threads(2)
folder = Path('models')
folder.mkdir(exist_ok=True)
for name, expected in files.items():
    path = folder / (name + '.safetensors')
    if not path.exists():
        url = f'https://huggingface.co/timm/{name}/resolve/main/model.safetensors'
        urllib.request.urlretrieve(url, path)
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f'Check file version or download integrity for {path}')
    model = timm.create_model(name, pretrained=False)
    model.load_state_dict(load_file(path), strict=True)
    print(name, path.stat().st_size, 'bytes | weights match | input',
          model.pretrained_cfg['input_size'], '| classes', model.num_classes)
