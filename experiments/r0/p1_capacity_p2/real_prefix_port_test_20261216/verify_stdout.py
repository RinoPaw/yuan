from pathlib import Path
import hashlib,re,sys,json
log=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(log).hexdigest()=="c332bef7f6e8dc7712e372f1d88d43b8381a476a856f223c16d0d9e52d228aa2"
raw=Path(sys.argv[2]).read_bytes()
assert hashlib.sha256(raw).hexdigest()=="4a85ec812f5f180f34ba1d6255187870bcbe3f8404f708e5332ddf8c52d74491"
table={(f'{r["config"]["model"]}/{r["config"]["bath"]}',r["config"]["replica"]):r for x in raw.splitlines() for r in [json.loads(x)]}
lines=log.decode().splitlines(); assert len(table)==288
rx=re.compile(r"^DONE (\d+)/288 arm=(\S+) rep=(\d+) ok=true accepted=(\d+) births=(\d+) deaths=(\d+) finalB=(\d+) tri_peak=(\d+) elapsed_chain=([0-9.]+)s total_elapsed=([0-9.]+)s$")
seen=set()
for ln in lines:
 m=rx.fullmatch(ln)
 if not m:continue
 n,arm,rep,*xs=m.groups(); assert int(n)==len(seen)+1
 key=(arm,int(rep)); assert key not in seen
 r=table[key]; seen.add(key)
 assert list(map(int,xs[:5]))==[r[k] for k in ("accepted","births","deaths","final_B","trivalent_peak")]
 assert float(xs[5])==round(r["elapsed_sec"],2)
assert len(seen)==288 and lines[-1].startswith("FINISH ok=288/288")
print("288/288 raw log ↔ rows match; "+re.search(r"go=\S+",lines[0]).group()+"; "+lines[-1].split(" results=")[0])
