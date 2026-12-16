"""Read-only P2 register checks. No archived code execution or unpacking."""
from collections import Counter
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from tarfile import open as tar_open
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
P2 = HERE.parent
BASE = "e42f0f9ca21e86438b16a5bd6256f94d63fc6d44"
EARLY = "2963c1950248241952701c6eca4e671d498ba7804505aac19d763d0744d83509"
FINAL = "057787b5b90c59285a7eced21ac733130248be6f0d92cb61be958f6cd0bd69d3"


def require(ok, label):
    if not ok:
        raise SystemExit("MISMATCH: " + str(label))


def digest(stream):
    obj = sha256()
    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
        obj.update(chunk)
    return obj.hexdigest()


def file_hash(path):
    with path.open("rb") as f:
        return digest(f)


def check_manifest(name):
    names = set()
    for line in (HERE / name).read_text(encoding="utf-8").splitlines():
        checksum, key = line.split("  ", 1)
        full = P2 / key
        require(key not in names and full.resolve().is_relative_to(P2)
                and full.resolve() == full and full.is_file(), key)
        require(checksum == file_hash(full), key)
        names.add(key)
    return names


def check_register():
    def key(path):
        return path.relative_to(P2).as_posix()

    anchor = "REGISTER_ANCHOR.sha256"
    register = "REGISTER_SHA256SUMS"
    require(check_manifest(anchor) == {key(HERE / register)}, "anchor")
    rows = check_manifest(register)
    inputs = check_manifest("EVIDENCE_SHA256SUMS")
    require(len(inputs) == 39 and not rows & inputs, "baseline")
    files = {key(p) for p in HERE.rglob("*") if p.is_file() or p.is_symlink()}
    payload = files - {key(HERE / anchor), key(HERE / register)}
    require({p for p in rows if p.startswith(HERE.name + "/")} == payload,
            "register directory coverage")
    print("SHA256 baseline", len(inputs), "local", len(payload),
          "supplementary", len(rows - payload), "outer anchor 1")

    l2 = P2 / "l2_crosscheck_20261216"
    for model in ("A", "A2", "A3"):
        data = json.loads((l2 / (model + ".roundoff.json")).read_bytes())
        tail = data["max_difference"]
        acc, prob = Decimal.from_float(tail["acc_abs"]), Decimal.from_float(tail["p_abs"])
        require(data["scalar_nonidentical"] == 0 and data["model"] == model, model)
        require(Decimal("5.55e-17") < acc <= Decimal("5.552e-17") < Decimal("2e-15")
                and prob <= Decimal("4.337e-19"), "vector tails")
        print(model, "scalar mismatches 0; vector acc/p", tail["acc_abs"], tail["p_abs"])

    logs = [(l2 / "NATIVE_L2_REPLAY.log").read_text(encoding="utf-8"),
            (HERE / "SAVED_MASS.log").read_text(encoding="utf-8")]
    for field, bound, index, count in (
        ("max_ldb", "7.78e-16", 0, 6), ("max_row", "4.45e-16", 0, 6),
        ("max_cycle", "2.00e-15", 0, 6), ("Gibbs_logDB", "3.56e-15", 1, 3),
        ("macro_L1", "4.067e-13", 1, 3), ("saved_absDB", "2.673e-18", 1, 3),
        ("orbit_resid_L1", "9.946e-12", 1, 6), ("max_MFWAB_drift", "1.197e-11", 1, 3),
        ("entropy_minus_power", "1.501e-11", 1, 3),
    ):
        values = [abs(Decimal(x)) for x in re.findall(r"\b" + field + r"=(\S+)", logs[index])]
        require(len(values) == count and max(values) <= Decimal(bound), field)
        print("logged", field, "max", max(values), "<=", bound)


def check_history(base, packages):
    # Hash regular files as stored, including manifests. No inference from filenames.
    article = (HERE / "P2_SIGNOFF_MATRIX.md").read_text(encoding="utf-8")
    outer = dict(re.findall(r"^\| (\S+\.(?:zip|tar\.gz)) \| ([a-f0-9]{64}) \|$",
                            article, flags=re.MULTILINE))
    require(len(outer) == len(packages) == 5 and {p.name for p in packages} == set(outer),
            "five archives")
    seen = Counter()
    for p in base.rglob("*"):
        require(not p.is_symlink(), "unexpected link")
        if p.is_file():
            seen[file_hash(p)] += 1
    require(seen.total() == 124 and file_hash(base / HERE.name / "P2_SIGNOFF_MATRIX.md")
            == "30ba751728b09c4656492f6cec04a022cea639377516422f4c2ce09e9386ccaa", BASE)
    print("base P2 regular files", seen.total())
    for p in sorted(packages, key=lambda path: path.name):
        require(file_hash(p) == outer[p.name], p.name)
        start = seen.total()
        if p.name.endswith(".zip"):
            with ZipFile(p) as z:
                for item in z.infolist():
                    if not item.is_dir():
                        with z.open(item) as f:
                            seen[digest(f)] += 1
        else:
            with tar_open(p, "r:gz") as t:
                for item in t:
                    if item.isfile():
                        with t.extractfile(item) as f:
                            seen[digest(f)] += 1
        print(p.name, "SHA256 matched; members", seen.total() - start)
    require(seen.total() == 943, "archive scope")
    with ZipFile(next(p for p in packages if p.name == "P2-CAL_v04_reference_raw.zip")) as z:
        def read(name):
            return z.read("calibration/" + name)

        def lines(name):
            return [line.split("  ", 1) for line in read(name).decode().splitlines()]

        history = lines("SOURCE_HISTORY_SHA256SUMS")
        require([h for h, f in history if f == "run_cal.sh"] == [EARLY, FINAL],
                "script history")
        require([(h, f) for h, f in history if not seen[h]] == [(EARLY, "run_cal.sh")],
                "recheck missing items")
        print("CAL history rows", len(history), "distinct hashes", len({h for h, _ in history}),
              "early script hits", seen[EARLY], "final hits", seen[FINAL])
        source = lines("SOURCE_SHA256SUMS")
        frozen = json.loads(read("RUN_MANIFEST.json"))["files_sha256"]
        require(read("RUN_MANIFEST.json") == (base / "calibration_v04/RUN_MANIFEST.json").read_bytes(),
                "CAL manifest")
        require(len(source) == len({f for h, f in source}) == 13 and len(frozen) == 5
                and [FINAL, "run_cal.sh"] in source and "SOURCE_SHA256SUMS" in frozen, "CAL binding")
        for h, name in source + [(h, f) for f, h in frozen.items()]:
            require(sha256(read(name)).hexdigest() == h, name)
        a, b, joined = (json.loads(read(name))["runs"] for name in (
            "2.fullspectral.json", "parallel_start2/2.fullspectral.json",
            "2.merged.fullspectral.json"))
        require(len(a) == 2 and len(b) == 1 and a + b == joined, "saved A3 starts")
        print("CAL archived final sources 13/13; manifest inputs 5/5; A3 saved starts 2+1=3")
    print("HISTORICAL_SOURCE_GAP; early run_cal.sh absent in 943 entries only")


if __name__ == "__main__":
    if len(sys.argv) not in (1, 7):
        raise SystemExit("usage: verify_signoff_register.py [E42_P2 ZIP1 ZIP2 ZIP3 ZIP4 TGZ]")
    check_register()
    if len(sys.argv) == 7:
        check_history(Path(sys.argv[1]), list(map(Path, sys.argv[2:])))
