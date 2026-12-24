"""UCA 2017 author trial-1 engineering smoke. No trajectory run in this script.
Inputs: ed5dffcc src/stringmol.cpp, unmodified 2.1a config, same-tag ALXII.
Run: python3 prepare_smoke.py <source> <config> <matrix> <new-output-dir>
Compile the adapted source alone in an isolated tree; use exactly one trial,
100 updates at most (NSTEPS=99), WALL=10s, seed=15111523 (development).
Only the trial-1 automatic seed choice is changed in source. The scientific
config is preserved except for matrix portability and bounded batch limits.
"""
import argparse
import hashlib
from pathlib import Path

SOURCE = "f22fa1faf7c0d1bd02092bc09b19f0c28a4480d5"
CONF = "ccf25cc81bbe1d1b1da601ead04ae3827ac318356744e3f4445309f37d1db374"
MATRIX = "be6d92febf0ae99f507b2d385bbae45c3c7a8351476de14b3f182c29e6952ecf"
SEED = 15111523

def require(ok, message):
    if not ok:
        raise ValueError(message)

def edit_source(src):
    ident = hashlib.sha1(b"blob " + str(len(src)).encode() + b"\0" + src).hexdigest()
    require(ident == SOURCE, "Unexpected pristine source")
    function = b"int SmPm_AlifeXII(int argc, char *argv[]){"
    start = src.index(function)
    stop = src.index(b"\n}", start)
    old, new = b"initmyrand(-1)", b"initmyrand(" + str(SEED).encode() + b")"
    snippet = src[start:stop]
    require(snippet.count(old) == 1, "Unrecognized trial-1 seed anchor")
    cooked = src[:start] + snippet.replace(old, new, 1) + src[stop:]
    require(cooked[:start] == src[:start] and cooked.endswith(src[stop:]),
            "Unexpected source change outside trial 1")
    return cooked

def edit_config(raw, matrix):
    require(hashlib.sha256(raw).hexdigest() == CONF, "Unexpected 2.1a config")
    require(hashlib.sha256(matrix.read_bytes()).hexdigest() == MATRIX,
            "Unexpected matrix")
    require(not any(c.isspace() for c in str(matrix)), "Matrix path contains whitespace")
    lines = raw.decode("ascii").splitlines(keepends=True)
    require(sum(line.split()[:1] == ["NSTEPS"] for line in lines) == 0,
            "Active NSTEPS in input")
    replace = {
        "NTRIALS": "NTRIALS 1\n",
        "SUBMAT": "SUBMAT " + str(matrix) + "\n",
    }
    for key in replace:
        require(sum(line.split()[:1] == [key] for line in lines) == 1,
                "Expected one " + key)
    fixed = [replace.get(line.split()[0], line) if line.split() else line
             for line in lines]
    require(sum(l.startswith("AGENT ") for l in lines) == 3, "unexpected start")
    return ("".join(fixed).rstrip("\n") + "\nNSTEPS 99\n").encode("ascii")

def main():
    parser = argparse.ArgumentParser()
    for param in ("source", "config", "matrix", "out"):
        parser.add_argument(param, type=Path)
    args = parser.parse_args()
    code = edit_source(args.source.read_bytes())
    config = edit_config(args.config.read_bytes(), args.matrix.resolve())
    args.out.mkdir()
    (args.out / "stringmol.cpp").write_bytes(code)
    (args.out / "smoke.conf").write_bytes(config)
    print("PREPARED ONLY: trial=1, seed=15111523, NTRIALS=1, NSTEPS=99, wall=10s")

if __name__ == "__main__":
    main()
