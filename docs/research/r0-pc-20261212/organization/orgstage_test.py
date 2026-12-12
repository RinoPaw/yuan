from pathlib import Path
import hashlib,sys,subprocess
base=Path(__file__).resolve().parent
def digest():
    return {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in base.glob("orgstage_*summary.csv")}
before=digest()
assert __debug__ and sys.flags.optimize==0
jobs=['stats','stats_e','stats_f','stats_g','stats_g2','stats_h','verify','verify_ef','verify_g','verify_g2','verify_h','exception','audit']
ps={name:subprocess.Popen([sys.executable,"-B",str(base/f'orgstage_{name}.py')],stdout=subprocess.PIPE,stderr=subprocess.STDOUT) for name in jobs[:-1]}
results=[]
for name,p in ps.items():
    print(name,flush=True)
    log=p.communicate()[0].decode("utf8").replace("\r","")
    results.append('## '+name+'\n'+log)
    assert p.returncode==0,(name,log[-1200:])
p=subprocess.run([sys.executable,"-B",str(base/'orgstage_audit.py')],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,check=True)
results.append('## audit\n'+p.stdout.decode('utf8').replace('\r',''))
after=digest()
assert len(after)==6 and (not before or before==after)
results.append('## SHA256\n'+'\n'.join(f'{value}  {name}' for name,value in sorted(after.items())))
(base/'orgstage_checklog.txt').write_text('\n'.join(results),encoding='utf8')
print('PASS 13 jobs',len(after),'tables comparable')
