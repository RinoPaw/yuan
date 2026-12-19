"""Infrastructure-only regression tests; no trajectories or random draws."""
import contextlib,io,json,sqlite3,tempfile,unittest
from unittest.mock import patch
from pathlib import Path
import run
from identity import open_sink,Side
def synthetic(i,arm,side=None):
    st=[1,1,24,1,1,5100];l=[[0]*4 for _ in range(2)]
    row=json.dumps([i,arm,1,-1,0,0,0,0,"null",0,"clock-null",st,st,l,[0,0],"full-window"]).encode()
    if side is not None:side(row)
    return [row],[],[],{"ticks":1,"exit":"full-window","four_counts_order_Iplus_Iminus_R_L":l,"fuel_in_out":[0,0],"end":st}
class Failsafe(unittest.TestCase):
    def test_real_sqlite_rejection_disables_only_identity(self):
        with tempfile.TemporaryDirectory() as t:
            db=open_sink(Path(t)/"db")
            db.execute("PRAGMA query_only=ON");s=Side(db,0,"weak")
            r1=synthetic(0,"weak",s);r2=synthetic(0,"weak",s)
            self.assertEqual(r1,r2);self.assertEqual(s.failed["from_tick"],1);self.assertEqual(s.seq,1)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM notes").fetchone(),(0,));db.close()
    def test_side_database_unavailable_at_launch(self):
        with tempfile.TemporaryDirectory() as t,patch.object(run,"open_sink",side_effect=sqlite3.OperationalError("offline")),patch.object(run,"native",side_effect=synthetic),contextlib.redirect_stdout(io.StringIO()):
            p=Path(t)/"result";run.batch(p);r=json.loads((p/"results.json").read_text())
            self.assertEqual((r["windows"],r["tickets"],r["identity_complete"]),(772,772,0))
            self.assertFalse(r["cohorts"]["X"]["gates"]["complete_identity"])
            self.assertTrue(all(w["side"]["from_tick"]==1 for w in json.loads((p/"windows.json").read_text())))
    def test_rank_to_seat_exhaustive_small_pool(self):
        from identity import Identity
        s=Identity(0,"weak")
        for m in range(64):
            live={i for i in range(6) if m>>i&1}
            self.assertEqual([s.rank(live,r) for r in range(6)],sorted(live)+sorted(set(range(6))-live))
if __name__=="__main__":unittest.main()
