from pathlib import Path
import json,sys
old=Path('pairs-first.jsonl')
old_rows=[json.loads(x) for x in old.read_text().splitlines()]
done={(x['pair'],x['cell'],x['mode']) for x in old_rows}
assert len(done)==len(old_rows)
p=Path('run.py')
src=p.read_text()
oldline='                arms={a:h.armfit(a,mode,X,y,T,z,hidden,s,n) for a in methods}'
assert src.count(oldline)==1
src=src.replace(oldline,'''                if (i,idx,mode) in resume_done:
                    continue
                for attempt in (1,2):
                    try:
                        arms={a:h.armfit(a,mode,X,y,T,z,hidden,s,n) for a in methods}
                        break
                    except h.StopSearch:
                        print("INCOMPLETE_SIGNAL",i,idx,mode,attempt,file=sys.stderr,flush=True)
                        h.signal.setitimer(h.signal.ITIMER_REAL,0)
                else:
                    print("MISSING_KEY",i,idx,mode,file=sys.stderr,flush=True)
                    continue''')
exec(compile(src,str(p),'exec'),dict(__name__='__main__',__file__=str(p.resolve()),resume_done=done))
