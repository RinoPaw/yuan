"""阿原人工生命实验室。运行 python app.py 或 python app.py --export lab.html"""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
if (ROOT/'_vendor').is_dir():
    sys.path.insert(0,str(ROOT/'_vendor'))
from flask import Flask, Response

def read(p):
    return (ROOT/p).read_text(encoding='utf-8')

def render():
    src=lambda n:read('static/'+n+'.js')
    shared=src('c0')+'\n'+src('fork')
    main='\n'.join(src(n) for n in ('lens','detect','app','experiment','study'))
    html=read('template.html').replace('/*STYLE*/',read('static/lab.css')+'\n'+read('static/yuan.css'))
    html=html.replace('/*LEARN*/',read('data/observer.json'))
    html=html.replace('/*DATA*/',read('data/history.json').replace('<','\\u003c'))
    html=html.replace('<script>/*CODE*/</script>','<script id="core">'+shared+'</script>\n<script>'+main+'</script>')
    hashes=' '.join("'sha256-"+base64.b64encode(hashlib.sha256(x.encode()).digest()).decode()+"'" for x in (shared,main))
    return html, hashes

html,hashes=render()
app=Flask(__name__,static_folder=None)
@app.get('/')
def index():
    policy=("default-src 'none'; img-src data:; style-src 'unsafe-inline'; "
            "script-src "+hashes+"; worker-src blob:; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
    return Response(html,content_type='text/html; charset=utf-8',headers={
        'Content-Security-Policy':policy,'Cache-Control':'no-store',
        'X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer'})

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--export',type=Path)
    ap.add_argument('--port',type=int,default=5076)
    args=ap.parse_args()
    if args.export:
        args.export.write_text(html,encoding='utf-8')
    else:
        app.run(host='127.0.0.1',port=args.port,debug=False)

