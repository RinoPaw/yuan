import os,json,fcntl,hashlib,datetime,tempfile
from pathlib import Path
root=Path.home()/'yuan-literature'
ar=root/'ai-reading'
def sha(x):return hashlib.sha256(x).hexdigest()
def put(p,b):
    with tempfile.NamedTemporaryFile(dir=p.parent,delete=False) as f:
        f.write(b);f.flush();os.fsync(f.fileno())
    os.chmod(f.name,p.stat().st_mode & 0o777)
    os.replace(f.name,p)
with open(root/'.literature-tsv.lock','a') as lock:
    fcntl.flock(lock,fcntl.LOCK_EX)
    files=[root/'literature.tsv',ar/'catalog.jsonl',ar/'summary.json']
    original=[p.read_bytes() for p in files]
    raw,c,summary=original
    z=json.loads(summary);assert z['entries']==415 and z['manifest_sha256']==sha(raw)
    assert sha(raw)=='3c1b041ee3f59c0e0a10e55537a6b4e79a02c87f5f32cf1a74f8332fc1898a41'
    assert raw.endswith(b'\n') and c.endswith(b'\n')
    for i,row in enumerate(Path('selected.tsv').read_text().splitlines(),416):
        id,status,name,ref,src,url=row.split('\t')
        assert int(id)==i and src.encode() not in raw and not (root/name).exists()
        raw+=(row+'\n').encode()
        meta=dict(id=id,reference=ref,archive_status=status,source_url=src,pdf_url=url,pdf_file=None,pdf_sha256=None,pdf_pages=0,text_file=None,chunks=0,low_text_pages=[],text_status='missing')
        c+=(json.dumps(meta,separators=(',',':'),ensure_ascii=False)+'\n').encode()
        z['missing_fulltext'].append(id)
    assert i==420 and len(c.splitlines())==420
    z.update(entries=i,manifest_sha256=sha(raw),created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
    new=[raw,c,(json.dumps(z,indent=2,ensure_ascii=False)+'\n').encode()]
    try:
        for p,b in zip(files,new):put(p,b)
        assert all(p.read_bytes()==b for p,b in zip(files,new))
    except BaseException:
        for p,b in zip(files,original):put(p,b)
        raise
    print('old/new',[(sha(a),sha(b)) for a,b in zip(original,new)])
