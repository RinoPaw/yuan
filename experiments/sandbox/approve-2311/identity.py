"""Native byte-only observer; no RNG, access to transition decisions, or physics feedback."""
import json,sqlite3
from collections import Counter
class Identity:
    def __init__(self,pair,arm):
        self.tag=f"{pair}:{arm}"
        self.live=[{0:(self.tag+f":{k}@0","initial")} for k in "XY"]
        self.bactive=[{0},{0}]
        self.moved=[{},{}]; self.issued={v[0] for x in self.live for v in x.values()}; self.closed=set()
        self.actions=Counter(); self.residence=[Counter(),Counter()];self.readers=Counter()
    def rank(self,active,r):
        a=sorted(active)
        if r<len(a): return a[r]
        j=r-len(a)
        for seat in a:
            if seat<=j:j+=1
            else:break
        return j
    def material(self,f,pool,seat):
        return self.moved[f].get((pool,seat),self.tag+f":{'XY'[f]}:{pool}{seat}")
    def note(self,raw):
        i,n,t,k,a,b,c,sel,label,d,v,s,post,led,fuel,end=json.loads(raw)
        q={"key":[i,n,t],"action":v,"material":None,"active_spell":None,"origin":None,
           "reader_material":None,"reader_spell":None,"product":None,"exit":None,"exchange_peer":None,
           "cut":end,"before_first_crossing":end!="capacity-censor"}
        for f in range(2):
            assert len(self.live[f])==s[f] and len(self.bactive[f])==s[3+f]
            for sp,org in self.live[f].values():
                assert sp=="UNKNOWN" or sp in self.issued-self.closed
                self.residence[f][org]+=1
        if v=="accepted" and k<4:
            f=k if k<2 else k-2
            act,ba=self.live[f],self.bactive[f]
            local=self.rank(act,a); m=self.material(f,"L",local)
            if k<2:
                reader=self.rank(self.live[1-f],c)
                sp,org=self.live[1-f][reader]
                q.update(reader_material=self.material(1-f,"L",reader),reader_spell=sp)
                self.readers[(f,org,d)]+=1
                if d==1:
                    assert local not in act
                    new=self.tag+f":{'XY'[f]}@{t}"
                    assert new not in self.issued
                    self.issued.add(new);act[local]=(new,"window_activation")
                    q.update(action="activate",material=m,active_spell=new,origin="window_activation",product=[m,new])
                else:
                    sp,org=act.pop(local)
                    q.update(action="reverse",material=m,active_spell=sp,origin=org,exit="inactive_local")
                    if sp!="UNKNOWN":
                        assert sp in self.issued and sp not in self.closed
                        self.closed.add(sp)
            else:
                bath=self.rank(ba,b);peer=self.material(f,"B",bath)
                self.moved[f]["L",local]=peer;self.moved[f]["B",bath]=m
                if d==1:
                    assert bath not in ba
                    ba.add(bath);sp,org=act.pop(local)
                    if sp!="UNKNOWN":
                        assert sp in self.issued and sp not in self.closed
                        self.closed.add(sp)
                    q.update(action="export",material=m,active_spell=sp,origin=org,exchange_peer=peer,exit="bath")
                else:
                    assert local not in act
                    ba.remove(bath);act[local]=("UNKNOWN","external_return")
                    q.update(action="return",material=peer,active_spell="UNKNOWN",origin="external_return",exchange_peer=m)
        elif v=="accepted":q["action"]="fuel_exchange"
        for f in range(2):
            assert len(self.live[f])==post[f] and len(self.bactive[f])==post[f+3]
        live=[sp for x in self.live for sp,org in x.values() if sp!="UNKNOWN"]
        assert len(set(live))==len(live) and set(live)==self.issued-self.closed
        self.actions[q["action"]]+=1
        return json.dumps(q,separators=(",",":"))
class Side:
    def __init__(self,db,pair,arm,fault=None):
        self.id=Identity(pair,arm);self.fault=fault;self.failed=None;self.db=db;self.seq=0
        self.key=f"{pair}:{arm}"
    def __call__(self,raw):
        if self.failed is not None:return
        self.seq+=1; text=self.id.note(raw); db=self.db;at=self.seq==3
        try:
            db.execute("BEGIN")
            if at and self.fault=="before":raise OSError("injected before write")
            if at and self.fault=="half":
                db.execute("INSERT INTO notes VALUES(?,?,?)",(self.key,self.seq,text[:len(text)//2]))
                raise OSError("injected half write")
            db.execute("INSERT INTO notes VALUES(?,?,?)",(self.key,self.seq,text))
            if at and self.fault=="flush":raise OSError("injected before commit")
            db.commit()
        except (OSError,sqlite3.Error) as err:
            try: db.rollback()
            except sqlite3.Error: pass
            self.failed={"from_tick":self.seq,"status":"INCOMPLETE","error":str(err)}
def open_sink(path):
    d=sqlite3.connect(path,isolation_level=None);d.execute("PRAGMA journal_mode=WAL");d.execute("PRAGMA synchronous=NORMAL")
    d.execute("CREATE TABLE notes(run TEXT, tick INTEGER, data TEXT, PRIMARY KEY(run,tick)) WITHOUT ROWID")
    return d
