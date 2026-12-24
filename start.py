import threading,time,urllib.request,webbrowser
import uvicorn

def launch():
    for _ in range(180):
        try:
            with urllib.request.urlopen('http://127.0.0.1:7860/health',timeout=2) as r:
                if r.status==200:
                    webbrowser.open('http://127.0.0.1:7860/')
                    return
        except OSError:
            time.sleep(1)
if __name__=='__main__':
    threading.Thread(target=launch,daemon=True).start()
    uvicorn.run('app:app',host='127.0.0.1',port=7860)
