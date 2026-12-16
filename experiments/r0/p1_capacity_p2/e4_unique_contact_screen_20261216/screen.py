"""Keep the exact existing 20ee258 fixture cohort, adding readout only at first qualifying event."""
import contextlib,io,json,sys
from pathlib import Path
base=Path(sys.argv[1]).read_text()
marker='                    uses+=1\n'
assert base.count(marker)==1
hook='''                    contact_cells=[jj for dd in range(4)
                                   if (jj:=r.nb.get((i,dd))) is not None and r.act(s[jj]) and r.contact(s[i],s[jj],dd)]
                    item["first_fuel_event"]["active_contacts"]=contact_cells
                    if contact_cells==[j]:
                        eligible.append([tick,eid,j,i,o,u,
                            "".join(format(z,"x") for z in s+b),
                            "".join(format(z,"x") for z in y+c)])
                        '''
# y,c are not yet assigned in original loop before post-acceptance token bookkeeping.
hook=hook.replace('                    contact_cells=', '                    yy,cc,_=r.transition(s,b,(a,i,o,u),0)\n                    contact_cells=',1).replace('for z in y+c','for z in yy+cc')
patched=base.replace(marker,hook.rstrip()+"\n"+marker)
env={"eligible":[],"__name__":"__main__"}
sys.argv=sys.argv[1:]
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(patched,sys.argv[0],"exec"),env)
cohort=[q for q in env["candidates"] if "first_fuel_event" in q]
assert len(cohort)==22 and env["uses"]==22 and env["pos"]==98557
cand=env["eligible"]
assert len(cand)==sum(len(q["first_fuel_event"]["active_contacts"])==1 for q in cohort)
print("cohort_lifetimes=%d distinct_first_ticks=%d sole_contact_lifetimes=%d sole_contact_ticks=%d" %
      (len(cohort),len({q["first_fuel_event"]["tick"] for q in cohort}),
       len(cand),len({q[0] for q in cand})),file=sys.stderr)
for item in sorted(cand,key=lambda q:(q[0],q[1])):print(*item)
