import zipfile,hashlib,re,ast,collections,shutil
from pathlib import Path
base=Path(__file__).resolve().parent
out=base.parent/'outputs'
assert out.is_dir() and out.resolve()==Path('C:/Users/rino/Documents/Codex/2026-12-09/neng/outputs').resolve()
dest=out/'yuan-organization-20261212.zip'
page=base/'yuan-organization-map-20261212.html'
shutil.copyfile(page,out/page.name)
digest=lambda x:hashlib.sha256(x).hexdigest()
arr=[p for p in sorted(base.glob('orgstage*')) if p.suffix!='.exe' and not re.fullmatch(r'orgstage_e_\d+_[13]\.csv',p.name) and p.name!='orgstage_package.py']
assert len(arr)==1237
assert collections.Counter(p.suffix for p in arr)=={'.csv':1154,'.check':48,'.py':16,'.cpp':8,'.txt':8,'.html':2,'.md':1}
for p in arr:
    if p.suffix=='.py':
        ast.parse(p.read_text(encoding='utf-8-sig'),filename=p.name)
        assert 'C:/Users/' not in p.read_text(encoding='utf-8-sig')
arr=[next(x for x in arr if x.suffix=='.md'),page]+[p for p in arr if p.suffix!='.md']
sha={}
with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
    for p in arr:
        data=p.read_bytes()
        name='README.md' if p.suffix=='.md' else p.name
        assert name not in sha and len(data)>0
        sha[name]=digest(data);z.write(p,name)
    z.writestr('SHA256SUMS.txt',''.join(x+'  '+n+'\n' for n,x in sorted(sha.items())))
with zipfile.ZipFile(dest) as z:
    assert len(z.namelist())==len(sha)+1
    check=dict(line.split('  ',1)[::-1] for line in z.read('SHA256SUMS.txt').decode().splitlines())
    assert sha==check
    for name,expected in check.items():assert digest(z.read(name))==expected,name
    assert z.read(page.name)==(out/page.name).read_bytes()
    print('PASS ZIP',len(z.namelist()),dest.stat().st_size,digest(dest.read_bytes()),'report',page.stat().st_size)

