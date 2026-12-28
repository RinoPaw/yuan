# 0529 · Side-ledger writer failure in a synthetic clock
Failure-isolation specification only. Rino has not selected a native policy. See [pinned sources](SOURCE-LOCK.md).
From this directory, with unoptimized Python:
```sh
python3 -I -B failiso_0529.py A
python3 -I -B failiso_0529.py B
python3 -B -m unittest -v test_failiso_0529.py
```
Each mode uses the same manufactured six-event tape, independent of 0447, no real random source or model input. Five prescribed draws per mock row. A legacy count row is sealed before attempting the side write. Known material and spell annotations are supplied by the tape; the upstream 0447 identity rules are not being reimplemented or revalidated. No kernel, real clock, archive or seeds are loaded.
The writer stages a single ticket under a private namespace and publishes it by same-filesystem rename after flush. The observer reads only published records. Before-first-write, partial-write and rejected-flush acknowledgements are injected; tests inspect the public view while the private write is still pending. A failed attempt cannot publish subsequent tickets. An explicit error/status belongs to the attempt, not to an invented identity row. Consumers must treat the failed ticket and any uncovered suffix as UNKNOWN and require a complete identity record before declaring a witness.
A keeps the count clock running after disabling the writer. B raises a whole-run abort after the already sealed failure ticket. The B verification command catches only the expected abort and exits successfully on a passing assertion suite; the underlying B run throws. A clean restart uses a new, exclusively created attempt namespace; no appending or recovery of partial records. A deliberately unsafe test control re-enables a failed writer to show how later published notes would invalidate the prefix even with the same full legacy wire.
Limit: process-local return status and public file visibility in these injected cooperative exceptions; no actual power loss, disk-full durability guarantee, directory fsync, native failure signalling or multi-process coordination is tested. Temporary directory naming is infrastructure, not a recorded model draw. No production wiring, research gate result or evidence of emergence. Native use requires a separate explicit decision.
