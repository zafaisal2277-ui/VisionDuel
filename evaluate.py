"""Run python evaluate.py [path to imagenette2-320]."""
import sys, json, csv, time, tarfile, hashlib, urllib.request
from pathlib import Path
from collections import Counter
import numpy as np
import torch
from PIL import Image
from engine import ROOT, SPECS, load_models, LABELS, tensor

classes = dict(zip('n01440764 n02102040 n02979186 n03000684 n03028079 n03394916 n03417042 n03425413 n03445777 n03888257'.split(),
                   [0,217,482,491,497,566,569,571,574,701]))
def prepare():
    base = Path(sys.argv[1]) if len(sys.argv)>1 else Path('imagenette2-320')
    if not base.exists():
        if len(sys.argv)>1: raise FileNotFoundError(base)
        archive = Path('imagenette2-320.tgz')
        if not archive.exists():
            urllib.request.urlretrieve('https://s3.amazonaws.com/fast-ai-imageclas/imagenette2-320.tgz', archive)
        with archive.open('rb') as f:
            assert hashlib.file_digest(f,'sha256').hexdigest()=='569b4497c98db6dd29f335d1f109cf315fe127053cedf69010d047f0188e158c'
        with tarfile.open(archive) as tf:
            for entry in tf:
                if entry.isfile() and Path(entry.name).name.startswith('ILSVRC2012_val_'):
                    tf.extract(entry,filter='data')
    paths=sorted(base.glob('*/*/ILSVRC2012_val_*.JPEG'),key=lambda p:p.name)
    assert len(set(p.name for p in paths))==500
    assert Counter(p.parent.name for p in paths)=={k:50 for k in classes}
    return paths

@torch.inference_mode()
def evaluate():
    paths=prepare()
    models=load_models()
    print([LABELS[i] for i in classes.values()],flush=True)
    with Image.open(paths[0]) as im: x=tensor(im)
    for net in models.values():
        for _ in range(20): net(x).softmax(1)
    rows=[]
    for i,p in enumerate(paths):
        with Image.open(p) as im: x=tensor(im)
        target=classes[p.parent.name]
        row=dict(file=p.name,split=p.parent.parent.name,truth=target,label=LABELS[target])
        for name in list(models)[::1 if i%2==0 else -1]:
            start=time.perf_counter_ns()
            probs=models[name](x).softmax(1)[0]
            row[name+'_ms']=round((time.perf_counter_ns()-start)/1e6,4)
            ids=probs.topk(5).indices.tolist()
            row[name]=ids[0]
            row[name+'_label']=LABELS[ids[0]]
            row[name+'_score']=round(float(probs[ids[0]]),6)
            row[name+'_top5']=int(target in ids)
        rows.append(row)
    metrics={}
    for name,spec in SPECS.items():
        ms=[r[name+'_ms'] for r in rows]
        metrics[name]=dict(top1=sum(r[name]==r['truth'] for r in rows),
            top5=sum(r[name+'_top5'] for r in rows),median=round(float(np.median(ms)),2),
            p95=round(float(np.percentile(ms,95)),2),bytes=(ROOT/'models'/(spec+'.safetensors')).stat().st_size,
            params=sum(p.numel() for p in models[name].parameters()))
    metrics['n']=len(rows)
    metrics['paired']=dict(Counter(('both','RepViT','SHViT','neither')[int(r['RepViT']!=r['truth'])*2+int(r['SHViT']!=r['truth'])] for r in rows))
    metrics['disagree']=sum(r['RepViT']!=r['SHViT'] for r in rows)
    with (ROOT/'predictions.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (ROOT/'web/results.json').write_text(json.dumps(metrics,indent=2))
    print(metrics)

if __name__=='__main__': evaluate()
