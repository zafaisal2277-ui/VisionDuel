from engine import *
import json,sys
dest=Path(sys.argv[1])
dest.mkdir(exist_ok=True)
(dest/'labels.json').write_text(json.dumps(LABELS))
for n,m in load_models().items():
    torch.onnx.export(m,torch.zeros(1,3,224,224),str(dest/(n+'.onnx')),input_names=['image'],output_names=['logits'],opset_version=17,dynamo=False)
    print(n,flush=True)
