---
title: VisionDuel
sdk: docker
app_port: 7860
---
# VisionDuel
Compare RepViT-M1.0 and SHViT-S3 on one image. Both pretrained networks return five ranked ImageNet predictions. The 3D bars are paired by rank, so verify the labels in the expanded list.

## Recorded results

| Model | Top-1 | Top-5 | Median CPU latency | Checkpoint |
|---|---:|---:|---:|---:|
| RepViT-M1.0 | 80.4% | 96.4% | 136.96 ms | 29.52 MB |
| SHViT-S3 | 78.4% | 95.6% | 60.15 ms | 57.32 MB |

These measurements cover 500 ImageNet validation images across ten classes on one CPU thread. See [per-image results](predictions.csv) and the [notebook](Evaluation.ipynb).

The local FastAPI application serves the Three.js interface in `web/`. The optional Pages frontend in `docs/` requires a configured Static Space. See [deployment status](DEPLOY.md) and the [published model files](https://huggingface.co/zain3333/visionduel-classifiers).

## Windows start
Extract the whole ZIP first. Install Python 3.12 x64 with the py launcher, double-click Run-Windows.bat and keep its terminal open. Installation requires internet. The browser opens at http://127.0.0.1:7860 when both networks have loaded. If it does not open, enter this address manually. Stop with Ctrl+C. Use Chrome or Edge with WebGL enabled.

## Manual start
In this folder, in a Python 3.12 virtual environment on x64 Windows or Linux, run

    python -m pip install torch==2.8.0 torchvision==0.23.0 --index-url https://download.pytorch.org/whl/cpu
    python -m pip install -r requirements.txt
    python fetch.py
    python start.py

The original classroom ZIP includes weights. A source-only checkout downloads the two missing files when fetch.py runs. The script verifies SHA-256 and checks every tensor against the architecture. If installation fails, verify Python and available disk space. On macOS omit the CPU index option. Run from this folder, not by double-clicking the HTML file.

## Reproduce the experiment
Open Evaluation.ipynb in this folder or run python evaluate.py (downloads approximately 326 MiB). To use existing data run python evaluate.py PATH_TO_imagenette2-320. This overwrites predictions.csv and web/results.json. Make a copy to keep the original latency results. No training is needed. We reuse published checkpoints.

Only ILSVRC2012_val_*.JPEG is selected from both reorganized folders. The split column describes the Imagenette folder, not the original split. Each original validation ID appears once. Ten classes contribute 50 examples each. Models still choose from 1,000 classes. The script alternates model order and times the CPU forward pass with softmax after 20 warm-ups per network. Latency depends on host load. The results apply only to this subset and hardware.

## API contract
GET /health lists loaded networks. Visit /docs for an interactive form. POST /predict takes one multipart field named file containing a JPEG, PNG or WebP up to 8 MB, 20 MP, 12000 pixels per side, aspect ratio at most 12. It returns RepViT and SHViT arrays, each with five {id,label,score} objects. Scores are probabilities from softmax over 1,000 outputs. The five values need not sum to one. No user images are deliberately retained. When using the public API, only upload images you are allowed to share.

    curl -F "file=@your-photo.jpg" http://127.0.0.1:7860/predict
    python test_api.py

Run these commands from a second terminal while the server is running. Replace your-photo.jpg with a path to your own photo. The API test generates a small test image when no sample files are present.

## Sources
- A. Wang et al., RepViT, IEEE/CVF CVPR 2024. https://ieeexplore.ieee.org/document/10657330/ and https://github.com/THU-MIG/RepViT
- S. Yun and Y. Ro, SHViT, IEEE/CVF CVPR 2024. https://ieeexplore.ieee.org/document/10656793/ and https://github.com/ysj9909/SHViT
- Checkpoints via Ross Wightman's timm. https://huggingface.co/timm/repvit_m1_0.dist_450e_in1k (Apache 2.0) and https://huggingface.co/timm/shvit_s3.in1k (MIT). Original safetensors unchanged. Included license notices apply.
- ImageNet / ILSVRC via Jeremy Howard, https://github.com/fastai/imagenette and https://www.image-net.org/ . Sample filenames preserve original validation IDs. Images belong to their respective owners.
- Python https://python.org, NumPy https://numpy.org, PyTorch and Torchvision https://pytorch.org, timm and Safetensors https://huggingface.co/docs, Pillow https://python-pillow.org, FastAPI https://fastapi.tiangolo.com, Uvicorn https://uvicorn.org, python-multipart https://github.com/Kludex/python-multipart and Jupyter https://jupyter.org
- Three.js r160 https://threejs.org bundled via jsDelivr under MIT (web/THREE-LICENSE.txt). Docker https://docker.com, GitHub CLI https://cli.github.com, Hugging Face Hub https://huggingface.co/docs/hub
- Testing and presentation tools include Playwright, Chromium, FFmpeg, ReportLab and python-pptx. ChatGPT assisted with coding, tests and writing. Review and explain the work in line with course policy.
