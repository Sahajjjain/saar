"""Launch the full-stack app locally after installing requirements."""
import os, sys, threading, webbrowser
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
try:
    import uvicorn, fastapi, sqlalchemy, pydantic
except ImportError:
    print('Install first: python -m pip install -r requirements.txt'); sys.exit(1)
if __name__=='__main__':
    port=int(os.environ.get('PORT','8000'))
    url=f'http://127.0.0.1:{port}/studio/'
    print('Open '+url+' | Swagger: http://127.0.0.1:'+str(port)+'/docs')
    threading.Timer(1.5, lambda:webbrowser.open(url)).start()
    uvicorn.run('backend.main:app',host='127.0.0.1',port=port)
