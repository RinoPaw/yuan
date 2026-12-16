"""Deterministic coverage and mutation tests. No native executable required."""
import io
import numpy as np
import l2_oracle as o


def fixture_tests():
    for model, n in [("A", 679127), ("A2", 217457), ("A3", 1801825)]:
        allowed = o.alphabets(model)
        states = o.state_set(model, allowed)
        assert len(states) == n
        # 0 and 1 both face north, so 01 is exposed.  A at 0 uses port 2.
        before = 0x70026
        controlled = 0x10026
        no_relation = 0x26
        inputs = [no_relation, controlled]
        if model != "A2":
            inputs.append(before)
        else:
            assert before not in states
        for s in inputs:
            assert s in states
        _, table = o.records(np.array(inputs, dtype="<u4"), allowed)
        for s in inputs:
            keys = {int(r["key"]): int(r["y"]) for r in table if r["x"] == s}
            assert (o.pack(0, 2) in keys) == (s != before or model == "A3")
            assert o.pack(0, 7) not in keys
            if s == no_relation:
                assert keys[o.pack(0, 6, 0, 0)] == controlled
                if model != "A2":
                    assert keys[o.pack(0, 6, 0, 6)] == before
                    assert keys[o.pack(1, 6, 2, 2)] == before
            else:
                assert o.pack(0, 1, 0) not in keys  # cannot block an existing edge
                assert o.pack(0, 0, 3) not in keys  # bound material cannot move
                u = 0 if s == controlled else 6
                assert keys[o.pack(0, 6, 0, u)] == no_relation
                assert sum(((k >> 8) & 7) == 6 for k in keys) == 2
    print("PASS: all state fibres and third-port fixtures")


def mutation_tests():
    a = o.alphabets("A")
    _, r = o.records(np.array([0, 0x26, 0x70026], dtype="<u4"), a)
    for column in o.RECORD.names + ("missing", "extra"):
        want, got = r.copy(), r.copy()
        if column == "missing":
            got = got[1:]
        elif column == "extra":
            want = want[1:]
        else:
            got[column][-1] += 1
        stats = dict(only_python=0, only_native=0, field_fail=0, fp_tails=0)
        stats.update({"max_native_abs_"+k: 0 for k in o.FLOAT_FIELDS})
        output = io.StringIO()
        o.compare(want, got, stats, output)
        assert stats["only_python"] + stats["only_native"] + stats["field_fail"] >= 1
        assert output.getvalue()
    print("PASS: 19 field mutations and missing/extra records detected")


if __name__ == "__main__":
    fixture_tests()
    mutation_tests()

