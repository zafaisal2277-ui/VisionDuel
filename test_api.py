import json,sys,urllib.request as req,urllib.error
from pathlib import Path
url=sys.argv[1].rstrip('/') if len(sys.argv)>1 else 'http://127.0.0.1:7860'
assert json.load(req.urlopen(url+'/health',timeout=120))['status']=='ok'
def call(blob):
    content=b'--duel\r\nContent-Disposition: form-data; name="file"; filename="image.jpg"\r\nContent-Type: image/jpeg\r\n\r\n'+blob+b'\r\n--duel--\r\n'
    return json.load(req.urlopen(req.Request(url+'/predict',content,{'Content-Type':'multipart/form-data; boundary=duel'}),timeout=90))
samples=list(Path('web/samples').glob('*.JPEG'))
if not samples:
    from PIL import Image
    from io import BytesIO
    img=BytesIO()
    Image.new('RGB',(224,224),'green').save(img,format='PNG')
    assert set(call(img.getvalue()))=={'RepViT','SHViT'}
for sample in samples:
    data=call(sample.read_bytes())
    assert set(data)=={'RepViT','SHViT'}
    for scores in data.values():
        assert len(scores)==5 and len({s['id'] for s in scores})==5
        p=[s['score'] for s in scores]
        assert min(p)>=0 and p==sorted(p,reverse=True) and sum(p)<=1.00001
    print(sample.name,*[scores[0]['label'] for scores in data.values()])
for blob,status in [(b'bad',422),(b'x'*8000001,413)]:
    try: call(blob)
    except urllib.error.HTTPError as e: assert e.code==status
    else: raise AssertionError('Invalid file accepted')
print('API checks passed')
