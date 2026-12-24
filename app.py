from io import BytesIO
import threading
from fastapi import FastAPI, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from PIL import Image
from engine import ROOT, load_models, classify, tensor

app=FastAPI(title="VisionDuel",version="1.0")
app.add_middleware(CORSMiddleware,allow_origins=['*'],allow_methods=['GET','POST'],allow_headers=['*'])
models=load_models()
lock=threading.Lock()

@app.get('/health')
def health():
    return {'status':'ok','models':list(models)}

@app.post('/predict')
def predict(file:UploadFile):
    blob=file.file.read(8_000_001)
    if len(blob)>8_000_000:
        raise HTTPException(413,'Maximum upload size is 8 MB.')
    try:
        with Image.open(BytesIO(blob), formats=['JPEG','PNG','WEBP']) as im:
            if im.width*im.height>20000000 or max(im.size)>12000 or max(im.size)>12*min(im.size):
                raise HTTPException(413,'Choose a smaller image with a less extreme aspect ratio.')
            x=tensor(im)
    except (OSError,ValueError,Image.DecompressionBombError,SyntaxError):
        raise HTTPException(422,'Choose a valid JPG, PNG or WebP image.')
    with lock:
        return classify(models,x)

app.mount('/',StaticFiles(directory=ROOT/'web',html=True),name='web')
