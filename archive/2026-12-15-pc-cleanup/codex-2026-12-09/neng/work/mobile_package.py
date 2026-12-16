import zipfile,hashlib,re,ast,collections,shutil
from pathlib import Path
base=Path(__file__).resolve().parent
out=base.parent/'outputs'
assert out.is_dir() and out.resolve()==Path('C:/Users/rino/Documents/Codex/2026-12-09/neng/outputs').resolve()
dest=out/'yuan-mobile-20261212.zip'
page=base/'yuan-mobile-20261212.html'
shutil.copyfile(page,out/page.name)
digest=lambda x:hashlib.sha256(x).hexdigest()
arr=[p for p in sorted(base.glob('mobile_*')) if p.is_file() and p.suffix!='.exe' and p.name!='mobile_package.py']
prior=[p for p in sorted(base.glob("contact_*.csv")) if re.fullmatch(r'contact_(j_starts|m_starts|l_long|m_long)_1264[23][0-9]{3}_[13]\.csv',p.name)]
assert len(prior)==512
old=out/'yuan-contact-20261212.zip'
assert digest(old.read_bytes())=='146f33a836207044bc5dac2a36276115b6501ad7f236358f21fd20844d1d48b1'
with zipfile.ZipFile(old) as z:
    for p in prior:assert p.read_bytes()==z.read(p.name)
arr+=prior
counts=collections.Counter(p.suffix for p in arr)
print(counts,flush=True)
assert counts=={'.csv':1243,'.py':9,'.cpp':3,'.hpp':1,'.txt':5,'.html':2,'.md':1,'.json':1}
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

