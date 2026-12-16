#!/usr/bin/env python3
"""Draft Leo evidence checker. No search, mutation, network or sign-off.

The only production inputs are an approved local export root and selections
from REFERENCES. Synthetic self-tests use a separate, in-memory reference map.
"""
import contextlib
import errno
import hashlib
import json
import os
import re
import stat
import sys
import time
import zipfile

BASELINE = "e2e4d249490e601a8173df9b344bbc61b035f00a"
REFERENCES = {
    "aeq_raw": ("P2-2_L2_reference_raw.zip", "f54941f7e84a7168190b9e7fbb9b4616ca3d7e9c89e5e35ee8d31ca8e75ced19", None),
    "aeq_lu_candidate": ("A_EQ_LU_candidate_20261216.zip", "cbb84088876c6734b2e90465e1ed1b17ff725ac9e11604d61128e5958ea059ba", None),
    "aeq_vector": ("0.eq.npy", "e793561db5fa37560d0382d3afa494cfdeedbbc01fa5dc85f8b2cc3bce9a9c02", "aeq_raw"),
    "aeq_lu_log": ("solve0.log", "e011df592f0568b36ce92d2c8dc8d4a4114cc62aa6f5e7c8ccb8a9eee2b4a224", "aeq_raw"),
    "aeq_cg_log": ("solve0_retry.log", "ff5c072a22d6ac50ada7e34209d607547f49df50956bb98c08f04e47ec60c416", "aeq_raw"),
    "aeq_result": ("0.result.json", "af7481438d9a51bfa67b2f39d8720089ad2c1f3d11b89f5731e8b85a37db014e", "aeq_raw"),
    "aeq_supplement": ("0.supplement.json", "ca933cc694e60efcbe90f7af6f7d8d47f0f90d7c808c672b43112c095624ed2d", "aeq_raw"),
    "aeq_states": ("0.states", "5e627299190db6ea38185790b4e81496be9746fbea8a2cfa48c15c91dc8e0d97", "aeq_raw"),
    "aeq_events": ("0.events", "ed1ed9a1ac11843a64246e1fdca0beb5e9d2a7271773d543b6807300b015c8d9", "aeq_raw"),
    "aeq_macro": ("0.macro", "e80144dfb8fb96086e923b639b8ac9503137f15c713bfcd5b942d6c6f8a755f5", "aeq_raw"),
    "aeq_projection": ("0.projection", "8efe34002a61eb4fe3cd27431b32d8d7e4769441401b1de653c855ab10a7fd7a", "aeq_raw"),
    "cal_raw": ("P2-CAL_v04_reference_raw.zip", "92f649d522c1085c76ec3f3090df7881be8170dd3d770a1f59fecc40b504191f", None),
    "cal_scan": ("calibration/SEED_SCAN.md", "af9f4fcf4d241fa493f7b85acefd6362ffcf0c4719514b50ed2ea4eed7023703", "cal_raw"),
    "cal_manifest": ("calibration/RUN_MANIFEST.json", "d0276a912ed9c08a1275aa33929bd489ace6f5d28198d7beb2c217b2d335df24", "cal_raw"),
    "cal_launch": ("calibration/launch.log", "721e0cb6d9763395f8efb943ff92016397b7cc6f3678ce435e0091a65530e7f9", "cal_raw"),
    "cal_after_spectrum": ("calibration/launch_after_spectrum.sh", "470142e6d0119551555f1d6083e392ddd8d3730662a6ecd0f32e966cc6d76029", "cal_raw"),
    "cal_script_final": ("calibration/run_cal.sh", "057787b5b90c59285a7eced21ac733130248be6f0d92cb61be958f6cd0bd69d3", "cal_raw"),
    "cal_script_early": ("calibration/run_cal.sh", "2963c1950248241952701c6eca4e671d498ba7804505aac19d763d0744d83509", "cal_raw"),
}
MAX_PLAN = 16 * 1024
MAX_BYTES = 2 * 1024**3
MAX_CONTAINER = 1024**3
MAX_MEMBER = 256 * 1024**2
MAX_SECONDS = 90
BLOCK = 256 * 1024
DRAFT = "leo-original-check-v1-draft"
PRIVATE_PARTS = {
    ".git", ".ssh", ".gnupg", ".aws", ".config", ".local", ".codex",
    ".cache", ".password-store", "appdata", "keychains", "credentials",
    "secrets", "keyrings",
}
SYSTEM_ROOTS = {"dev", "proc", "sys", "etc", "root", "boot", "usr", "run"}


class Status(Exception):
    def __init__(self, state, reason):
        super().__init__(reason)
        self.state, self.reason = state, reason


class PlanError(Exception):
    pass


def policy_ok():
    return (
        os.name == "posix"
        and all(hasattr(os, n) for n in ("O_DIRECTORY", "O_NOFOLLOW", "O_NONBLOCK"))
        and os.open in os.supports_dir_fd
        and os.stat in os.supports_dir_fd
        and os.stat in os.supports_follow_symlinks
    )


def root_parts(text):
    if not isinstance(text, str) or len(text) > 4096 or not text.startswith("/"):
        raise PlanError
    if any(ord(c) < 32 or ord(c) == 127 for c in text):
        raise PlanError
    parts = text[1:].split("/")
    if len(parts) < 2 or any(p in {"", ".", ".."} for p in parts):
        raise PlanError
    folded = [p.casefold() for p in parts]
    if (
        folded[0] in SYSTEM_ROOTS
        or any(p in PRIVATE_PARTS for p in folded)
        or (folded[0] in {"home", "users"} and len(parts) < 3)
        or text.rstrip("/") == os.environ.get("HOME", "").rstrip("/")
    ):
        raise PlanError
    return parts


def load_plan(raw, refs=REFERENCES):
    def unique_pairs(pairs):
        out = {}
        for k, v in pairs:
            if k in out:
                raise PlanError
            out[k] = v
        return out

    if len(raw) > MAX_PLAN:
        raise PlanError
    try:
        p = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_pairs)
    except (UnicodeError, ValueError, RecursionError):
        raise PlanError from None
    if type(p) is not dict or set(p) != {"schema", "root", "scope", "checks"}:
        raise PlanError
    if type(p["schema"]) is not int or p["schema"] != 1:
        raise PlanError
    if type(p["scope"]) is not str or not re.fullmatch(r"[A-Z]{1,6}-[0-9]{1,3}", p["scope"]):
        raise PlanError
    root_parts(p["root"])
    if type(p["checks"]) is not dict or not set(p["checks"]).issubset(refs):
        raise PlanError
    for k, mode in p["checks"].items():
        if not isinstance(mode, str) or mode not in {"loose", "zip", "skip", "declined", "unknown"}:
            raise PlanError
        if mode == "zip" and refs[k][2] is None:
            raise PlanError
    return p


def fixed_parts(rel):
    parts = rel.split("/")
    if any(not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", p)
           or p.casefold() in PRIVATE_PARTS for p in parts):
        raise Status("NOT_CHECKED", "REFERENCE_NAME_POLICY")
    return parts


def open_dir(parent, segment, expected_dev=None):
    info = os.stat(segment, dir_fd=parent, follow_symlinks=False)
    if not stat.S_ISDIR(info.st_mode):
        raise Status("NOT_CHECKED", "LINK_OR_NON_DIRECTORY")
    fd = os.open(segment, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
    actual = os.fstat(fd)
    if (
        not stat.S_ISDIR(actual.st_mode)
        or (actual.st_dev, actual.st_ino) != (info.st_dev, info.st_ino)
        or (expected_dev is not None and expected_dev != actual.st_dev)
    ):
        os.close(fd)
        raise Status("NOT_CHECKED", "DIRECTORY_CHANGED_OR_CROSS_DEVICE")
    return fd


@contextlib.contextmanager
def root_handle(root):
    if not policy_ok():
        raise Status("NOT_CHECKED", "NO_SAFE_NOFOLLOW_CAPABILITY")
    parts = root_parts(root)
    # Opens only descriptors for explicitly named components; never lists any directory.
    with contextlib.ExitStack() as stack:
        fd = os.open("/", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        stack.callback(os.close, fd)
        for segment in parts:
            fd = open_dir(fd, segment)
            stack.callback(os.close, fd)
        yield fd


def stamp(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_nlink,
            info.st_size, info.st_mtime_ns, info.st_ctime_ns)


@contextlib.contextmanager
def file_handle(rootfd, rel):
    parts = fixed_parts(rel)
    rootdev = os.fstat(rootfd).st_dev
    with contextlib.ExitStack() as stack:
        fd = rootfd
        for p in parts[:-1]:
            fd = open_dir(fd, p, rootdev)
            stack.callback(os.close, fd)
        before = os.stat(parts[-1], dir_fd=fd, follow_symlinks=False)
        if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1:
            raise Status("NOT_CHECKED", "LINK_OR_NON_REGULAR")
        if before.st_dev != rootdev:
            raise Status("NOT_CHECKED", "CROSS_DEVICE")
        leaf = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
        file = stack.enter_context(os.fdopen(leaf, "rb"))
        actual = os.fstat(file.fileno())
        if stamp(before) != stamp(actual) or not stat.S_ISREG(actual.st_mode):
            raise Status("UNKNOWN", "FILE_CHANGED")
        try:
            yield file, actual
        finally:
            # Even equal bytes are not a valid result if the open input changed.
            if stamp(os.fstat(file.fileno())) != stamp(actual):
                raise Status("UNKNOWN", "FILE_CHANGED")


class Budget:
    def __init__(self, total=MAX_BYTES, seconds=MAX_SECONDS):
        self.remaining = total
        self.deadline = time.monotonic() + seconds

    def check(self):
        if time.monotonic() >= self.deadline:
            raise Status("NOT_CHECKED", "TIME_LIMIT")


def hash_bytes(fp, declared, limit, budget):
    budget.check()
    if declared < 0 or declared > limit or declared > budget.remaining:
        raise Status("NOT_CHECKED", "BYTE_LIMIT")
    sha = hashlib.sha256()
    count = 0
    while count < declared:
        budget.check()
        data = fp.read(min(BLOCK, declared - count))
        if not data:
            raise Status("UNKNOWN", "TRUNCATED_INPUT")
        count += len(data)
        budget.remaining -= len(data)
        sha.update(data)
    budget.check()
    if fp.read(1):
        raise Status("UNKNOWN", "SIZE_CHANGED")
    return sha.hexdigest()


def classify(ref_id, actual, refs):
    name, expected, _ = refs[ref_id]
    if actual == expected:
        return "HASH_MATCH", "REFERENCE_BYTES_ONLY"
    if any(n == name and h == actual for n, h, _ in refs.values()):
        return "HASH_DIFFERENT", "MATCHES_OTHER_KNOWN_VERSION"
    return "HASH_DIFFERENT", "NOT_REFERENCE_BYTES"


def problem(exc, missing):
    # Do not serialize exceptions, errno text or paths to the report.
    if isinstance(exc, Status):
        return exc.state, exc.reason
    if isinstance(exc, PermissionError):
        return "INACCESSIBLE", "PERMISSION"
    if isinstance(exc, FileNotFoundError):
        return missing
    if isinstance(exc, (zipfile.BadZipFile, NotImplementedError, RuntimeError)):
        return "UNKNOWN", "INVALID_OR_UNSUPPORTED_ARCHIVE"
    if isinstance(exc, OSError):
        if exc.errno == errno.ELOOP:
            return "NOT_CHECKED", "LINK_REFUSED"
        return "UNKNOWN", "READ_ERROR"
    return "UNKNOWN", "UNVERIFIED_READ"


def zip_member(z, name, budget):
    budget.check()
    fixed_parts(name)
    members = [m for m in z.infolist() if m.filename == name]
    if not members:
        return None
    if len(members) != 1:
        raise Status("UNKNOWN", "AMBIGUOUS_ZIP_MEMBER")
    m = members[0]
    kind = stat.S_IFMT(m.external_attr >> 16)
    if (m.orig_filename != name or m.is_dir() or kind not in (0, stat.S_IFREG)
            or m.flag_bits & 1
            or m.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)):
        raise Status("NOT_CHECKED", "UNSAFE_OR_UNSUPPORTED_ZIP_MEMBER")
    with z.open(m, "r") as fp:
        return hash_bytes(fp, m.file_size, MAX_MEMBER, budget)


def audit(plan, refs=REFERENCES, budget=None, opener=file_handle):
    budget = budget if budget is not None else Budget()
    rows = {}
    todo = {}
    for ref_id, (name, _, _) in refs.items():
        mode = plan["checks"].get(ref_id, "skip")
        row = {"item": ref_id, "name": name, "source": mode,
               "state": "NOT_CHECKED", "reason": "NOT_SELECTED"}
        rows[ref_id] = row
        if mode in ("loose", "zip"):
            todo[ref_id] = mode
        if mode == "declined":
            row.update(state="DECLINED", reason="OPERATOR_RECORDED")
        if mode == "unknown":
            row.update(state="UNKNOWN", reason="SOURCE_UNKNOWN")

    def set_row(i, outcome):
        rows[i].update(state=outcome[0], reason=outcome[1])

    def check_loose(rootfd, ref_id):
        name = refs[ref_id][0]
        try:
            budget.check()
            with opener(rootfd, name) as (f, info):
                actual = hash_bytes(f, info.st_size, MAX_CONTAINER, budget)
            return classify(ref_id, actual, refs)
        except (Status, OSError, RuntimeError) as e:
            return problem(e, ("NOT_FOUND_IN_SCOPE", "EXACT_LOCAL_FILE_ABSENT"))

    def check_container(rootfd, pack, wanted):
        local = {}
        try:
            budget.check()
            with opener(rootfd, refs[pack][0]) as (f, info):
                actual = hash_bytes(f, info.st_size, MAX_CONTAINER, budget)
                if actual != refs[pack][1]:
                    raise Status("UNKNOWN", "CONTAINER_FINGERPRINT_MISMATCH")
                f.seek(0)
                with zipfile.ZipFile(f, "r") as z:
                    for ref_id in wanted:
                        try:
                            member_hash = zip_member(z, refs[ref_id][0], budget)
                            local[ref_id] = (
                                ("NOT_FOUND_IN_SCOPE", "EXACT_ZIP_MEMBER_ABSENT")
                                if member_hash is None else classify(ref_id, member_hash, refs)
                            )
                        except (Status, OSError, zipfile.BadZipFile, RuntimeError, NotImplementedError) as e:
                            local[ref_id] = problem(e, ("UNKNOWN", "MEMBER_READ_ERROR"))
            return local
        except (Status, OSError, zipfile.BadZipFile, RuntimeError, NotImplementedError) as e:
            return {i: problem(e, ("NOT_CHECKED", "CONTAINER_NOT_AVAILABLE")) for i in wanted}

    if todo:
        try:
            with root_handle(plan["root"]) as rootfd:
                grouped = {}
                for ref_id, mode in todo.items():
                    if mode == "loose":
                        set_row(ref_id, check_loose(rootfd, ref_id))
                    else:
                        grouped.setdefault(refs[ref_id][2], []).append(ref_id)
                for pack, wanted in grouped.items():
                    for i, outcome in check_container(rootfd, pack, wanted).items():
                        set_row(i, outcome)
        except (OSError, Status) as e:
            for ref_id in todo:
                set_row(ref_id, problem(e, ("NOT_CHECKED", "ROOT_NOT_AVAILABLE")))

    return {"schema": 1, "draft": DRAFT, "scope": plan["scope"], "reference_commit": BASELINE,
            "scope_rule": "explicit_exact_names_only", "evidence_binding": "NOT_ASSESSED",
            "gate_decision": "UNCHANGED", "checks": list(rows.values())}


def self_test():
    import tempfile
    import unittest
    import warnings
    from pathlib import Path
    from unittest.mock import patch

    def h(b):
        return hashlib.sha256(b).hexdigest()

    @unittest.skipUnless(policy_ok(), "safe POSIX descriptor capability unavailable")
    class Tests(unittest.TestCase):
        def setUp(self):
            self.tmp = tempfile.TemporaryDirectory()
            self.addCleanup(self.tmp.cleanup)
            self.root = Path(self.tmp.name) / "export"
            self.root.mkdir()
            self.refs = {
                "ok": ("known.txt", h(b"known"), None),
                "missing": ("absent.txt", h(b"expected"), None),
                "denied": ("denied.txt", h(b"denied"), None),
                "unused": ("untouched.txt", h(b"untouched"), None),
                "unknown": ("unknown.txt", h(b"?"), None),
                "declined": ("declined.txt", h(b"x"), None),
                "old": ("script.txt", h(b"older"), None),
                "new": ("script.txt", h(b"newer"), None),
            }
            (self.root / "known.txt").write_bytes(b"known")
            (self.root / "script.txt").write_bytes(b"newer")

        def report(self, checks, **kwargs):
            p = {"schema": 1, "root": str(self.root), "scope": "TEST-1", "checks": checks}
            result = audit(load_plan(json.dumps(p).encode(), self.refs), self.refs, **kwargs)
            self.assertNotIn(str(self.root), json.dumps(result))
            self.assertEqual(result["evidence_binding"], "NOT_ASSESSED")
            return {x["item"]: x for x in result["checks"]}

        def pack(self, kind):
            target = "records/member.txt"
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", UserWarning)
                with zipfile.ZipFile(self.root / "fixed.zip", "w") as z:
                    if kind == "symlink":
                        m = zipfile.ZipInfo(target)
                        m.create_system = 3
                        m.external_attr = (stat.S_IFLNK | 0o777) << 16
                        z.writestr(m, b"fixture")
                    else:
                        if kind != "absent":
                            z.writestr(target, b"member-data")
                        if kind == "duplicate":
                            z.writestr(target, b"duplicate")
                        # Never opened; no extraction or path following.
                        z.writestr("unselected.txt", b"not requested")
            self.refs["pack"] = ("fixed.zip", h((self.root / "fixed.zip").read_bytes()), None)
            self.refs["member"] = (target, h(b"member-data"), "pack")

        def test_distinct_statuses_and_no_unselected_reads(self):
            called = []
            @contextlib.contextmanager
            def opened(fd, name):
                called.append(name)
                if name == "denied.txt":
                    raise PermissionError("private example")
                with file_handle(fd, name) as pair:
                    yield pair
            got = self.report({"ok": "loose", "missing": "loose", "denied": "loose",
                               "old": "loose", "unknown": "unknown", "declined": "declined"},
                              opener=opened)
            self.assertEqual(called, ["known.txt", "absent.txt", "denied.txt", "script.txt"])
            self.assertEqual(got["ok"]["state"], "HASH_MATCH")
            self.assertEqual(got["missing"]["state"], "NOT_FOUND_IN_SCOPE")
            self.assertEqual(got["denied"]["state"], "INACCESSIBLE")
            self.assertEqual(got["unused"]["state"], "NOT_CHECKED")
            self.assertEqual(got["unknown"]["state"], "UNKNOWN")
            self.assertEqual(got["declined"]["state"], "DECLINED")
            self.assertEqual(got["old"]["reason"], "MATCHES_OTHER_KNOWN_VERSION")

        def test_file_link_refused(self):
            outside = Path(self.tmp.name) / "outside.txt"
            outside.write_bytes(b"fixture")
            (self.root / "absent.txt").symlink_to(outside)
            self.assertEqual(self.report({"missing": "loose"})["missing"]["reason"], "LINK_OR_NON_REGULAR")

        def test_directory_link_refused(self):
            outside = Path(self.tmp.name) / "outside"
            outside.mkdir()
            (outside / "member.txt").write_bytes(b"fixture")
            (self.root / "records").symlink_to(outside)
            self.refs["member"] = ("records/member.txt", h(b"fixture"), None)
            self.assertEqual(self.report({"member": "loose"})["member"]["reason"], "LINK_OR_NON_DIRECTORY")

        def test_root_symlink_refused(self):
            alias = Path(self.tmp.name) / "alias"
            alias.symlink_to(self.root)
            self.root = alias
            self.assertEqual(self.report({"ok": "loose"})["ok"]["reason"], "LINK_OR_NON_DIRECTORY")

        def test_hardlink_refused(self):
            os.link(self.root / "known.txt", self.root / "alias.txt")
            self.assertEqual(self.report({"ok": "loose"})["ok"]["reason"], "LINK_OR_NON_REGULAR")

        def test_missing_root_is_not_missing_file(self):
            self.root = self.root / "does-not-exist"
            self.assertEqual(self.report({"missing": "loose"})["missing"]["state"], "NOT_CHECKED")

        def test_zip_member_exact_no_unselected_payload(self):
            self.pack("normal")
            names = []
            original = zipfile.ZipFile.open
            def open_record(z, name, *a, **kw):
                names.append(name.filename if isinstance(name, zipfile.ZipInfo) else name)
                return original(z, name, *a, **kw)
            with patch.object(zipfile.ZipFile, "open", open_record):
                self.assertEqual(self.report({"member": "zip"})["member"]["state"], "HASH_MATCH")
            self.assertEqual(names, ["records/member.txt"])
            self.assertFalse((self.root / "records").exists())

        def test_zip_duplicate_unknown(self):
            self.pack("duplicate")
            self.assertEqual(self.report({"member": "zip"})["member"]["reason"], "AMBIGUOUS_ZIP_MEMBER")

        def test_zip_symlink_refused(self):
            self.pack("symlink")
            self.assertEqual(self.report({"member": "zip"})["member"]["reason"],
                             "UNSAFE_OR_UNSUPPORTED_ZIP_MEMBER")

        def test_zip_member_absence_is_scoped(self):
            self.pack("absent")
            self.assertEqual(self.report({"member": "zip"})["member"]["state"], "NOT_FOUND_IN_SCOPE")

        def test_zip_envelope_mismatch_is_not_member_absence(self):
            self.pack("normal")
            with (self.root / "fixed.zip").open("ab") as f:
                f.write(b"changed")
            self.assertEqual(self.report({"member": "zip"})["member"]["reason"],
                             "CONTAINER_FINGERPRINT_MISMATCH")

        def test_byte_limit_is_not_absence(self):
            self.assertEqual(self.report({"ok": "loose"},
                                         budget=Budget(total=1))["ok"]["state"], "NOT_CHECKED")

        def test_unknown_path_fields_rejected(self):
            with self.assertRaises(PlanError):
                self.report({"outside/private.txt": "loose"})

        def test_unsafe_platform_does_not_probe(self):
            with patch(__name__ + ".policy_ok", return_value=False):
                self.assertEqual(self.report({"ok": "loose"})["ok"]["reason"],
                                 "NO_SAFE_NOFOLLOW_CAPABILITY")

    result = unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    return 0 if result.wasSuccessful() else 1


def main(argv):
    if argv == ["--self-test"]:
        return self_test()
    if argv == ["--help"]:
        print("Draft. Reads an explicitly scoped JSON plan on stdin. --self-test uses synthetic data only.")
        return 0
    if argv:
        print("Invalid arguments; see --help.", file=sys.stderr)
        return 2
    try:
        plan = load_plan(sys.stdin.buffer.read(MAX_PLAN + 1))
        print(json.dumps(audit(plan), ensure_ascii=True, indent=2))
        return 0
    except PlanError:
        print("Invalid or out-of-policy plan; no source was checked.", file=sys.stderr)
        return 2
    except Exception:
        print("Unverified checker failure; do not infer absence.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
