"""Deterministic specifications: no native runner, seeds, archive or RNG."""
import hashlib
import json
import unittest
from identity_ledger_0447 import Case, Sidecar, START, UNKNOWN, ambiguity, lifecycle, scripted_flow


class Spec(unittest.TestCase):
    def setUp(self):
        self.wire,self.draws,self.side=scripted_flow(lifecycle(),True)
        self.legacy=list(map(json.loads,self.wire.splitlines()))
        self.rows=self.side.rows

    def test_forward_uses_prestate_reader_rank(self):
        # At the last activation there are two active Y's; change only spectator rank.
        common=(Case(244,1,1,0,0,0,1),)
        result=[]
        for c in (0,1):
            _,_,s=scripted_flow(common+(Case(245,0,1,0,c,0,1),),True)
            result.append((s.rows[1]["reader_material"],s.rows[1]["reader_spell"]))
            self.assertEqual((s.rows[1]["product"],s.rows[1]["origin"]),(["X01","X@245"],"window_activation"))
        self.assertEqual(result,[("Y00","Y@0"),("Y01","Y@244")])

    def test_reverse_closes_exact_spell_and_reactivation_issues_new_spell(self):
        a,r,b=self.rows[:3]
        self.assertEqual((a["material"],r["material"],b["material"]),("Y01",)*3)
        self.assertEqual((a["active_spell"],r["active_spell"],b["active_spell"]),("Y@1","Y@1","Y@3"))
        self.assertEqual((r["action"],r["exit"]["to"]),("reverse","inactive_local"))
        self.assertNotIn("Y@1",[z["reader_spell"] for z in self.rows[2:]])

    def test_return_swaps_both_existing_carriers_no_birth_no_new_spell(self):
        out,back=self.rows[6:8]
        self.assertEqual((out["material"],out["exchange_peer"]),(back["material"],back["exchange_peer"]))
        self.assertEqual((back["material"],back["active_spell"],back["origin"],back["product"]),
                         ("Y01",UNKNOWN,"external_return",None))
        self.assertEqual(self.legacy[7][13][1],[2,1,1,1]) # I+, I-, R, L: no production on return.
        self.assertIn(out["active_spell"],self.side.closed)

    def test_reader_unknown_after_bath_no_invented_witness(self):
        extra=Case(9,0,1,0,1,0,1)
        _,_,s=scripted_flow(lifecycle()[:8]+(extra,),True)
        self.assertEqual((s.rows[-1]["reader_material"],s.rows[-1]["reader_spell"]),("Y01",UNKNOWN))
        self.assertEqual(s.rows[-1]["action"],"activate") # uncertainty does not veto acceptance

    def test_crossing_booked_once_before_stop(self):
        cross=self.rows[-1]
        self.assertEqual((cross["ticket_key"][-1],cross["cut"],cross["exit"]["crossing"]),(12,"capacity-censor",True))
        self.assertFalse(cross["before_first_crossing"])
        self.assertEqual(self.legacy[-1][13][1][-1],self.legacy[-2][13][1][-1]+1)
        self.assertEqual(self.legacy[-1][12][4],2)
        self.assertEqual(len(self.rows),len(self.legacy))
        self.assertNotIn(13,[t for t,n,v in self.draws])

    def test_byte_hash_and_call_order_including_cut_identical(self):
        off,draws,_=scripted_flow(lifecycle(),False)
        self.assertEqual(off,self.wire)
        self.assertEqual(hashlib.sha256(off).digest(),hashlib.sha256(self.wire).digest())
        self.assertEqual(draws,self.draws)
        self.assertEqual(len(draws),5*len(self.rows))
        self.assertTrue(all(len(w)==16 for w in self.legacy))

    def test_noop_illegal_rejected_keep_identity_and_one_row(self):
        for ix in (3,4,5):
            self.assertEqual(self.rows[ix]["action"],self.legacy[ix][10])
            self.assertEqual(self.legacy[ix][11],self.legacy[ix][12])
            for field in ("material","product","exit","reader_spell"):
                self.assertIsNone(self.rows[ix][field])

    def test_synthetic_ambiguity_same_wire_different_exit_and_reader(self):
        a,da,sa=scripted_flow(ambiguity(),True,False)
        b,db,sb=scripted_flow(ambiguity(),True,True)
        self.assertEqual((a,da),(b,db))
        self.assertEqual(a,scripted_flow(ambiguity(),False)[0])
        for s,expected in [(sa,("Y00","Y@0","Y01","Y@244")),(sb,("Y01","Y@244","Y00","Y@0"))]:
            out,read=s.rows[1:]
            self.assertEqual((out["material"],out["active_spell"],read["reader_material"],read["reader_spell"]),expected)

    def test_final_live_chains_and_guard_against_orphan_duplicate_or_reuse(self):
        self.assertEqual(self.side.closed,{"Y@0","Y@1","Y@3","Y@10"})
        self.assertEqual(set(self.side.issued)-self.side.closed,{"X@0"})
        for violation in ("duplicate_material","orphan_live","reused_closed","wrong_owner"):
            with self.subTest(violation=violation):
                s=Sidecar()
                x,y=s.pools["X","local"][0],s.pools["Y","local"][0]
                if violation=="duplicate_material": y.material=x.material
                if violation=="orphan_live": x.spell="never-issued"
                if violation=="reused_closed": s.closed.add(x.spell)
                if violation=="wrong_owner": x.spell,y.spell=y.spell,x.spell
                with self.assertRaises(ValueError): s.audit(START)


if __name__=="__main__": unittest.main()
