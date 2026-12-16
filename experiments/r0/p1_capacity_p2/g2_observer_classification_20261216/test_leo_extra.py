#!/usr/bin/env python3
"""Synthetic-only supplemental checks for the pinned Leo checker."""
import contextlib
import hashlib
import json
import stat
import sys
import tempfile
import types
import unittest
import warnings
import zipfile
from pathlib import Path
from unittest.mock import patch

PIN = "d3a1beb9416a0424713277acfba1580bb48caa3a67147661e3f67be184924ff0"

def digest(data):
    return hashlib.sha256(data).hexdigest()

if len(sys.argv) != 2:
    raise SystemExit("Pass only the pinned checker source path.")
source = Path(sys.argv[1]).read_bytes()
if digest(source) != PIN:
    raise SystemExit("Source digest does not equal the pinned checker.")
checker = types.ModuleType("pinned_leo_checker")
exec(compile(source, "<pinned Leo checker>", "exec"), checker.__dict__)

@unittest.skipUnless(checker.policy_ok(), "safe POSIX descriptor capability unavailable")
class Fixtures(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(prefix="leo-extra-")
        self.addCleanup(t.cleanup)
        self.root = Path(t.name) / "fixture"
        self.root.mkdir()

    def audit(self, refs, checks, **kwargs):
        plan = checker.load_plan(json.dumps({
            "schema": 1, "root": str(self.root), "scope": "TEST-2", "checks": checks,
        }).encode(), refs)
        result = checker.audit(plan, refs, **kwargs)
        self.assertEqual(result["evidence_binding"], "NOT_ASSESSED")
        self.assertEqual(result["gate_decision"], "UNCHANGED")
        self.assertNotIn(str(self.root), json.dumps(result))
        return {row["item"]: (row["state"], row["reason"]) for row in result["checks"]}

    def test_symlink_same_bytes_inside_fixture_is_still_refused(self):
        (self.root / "data.txt").write_bytes(b"only toy data")
        (self.root / "exact.txt").symlink_to("data.txt")
        refs = {"item": ("exact.txt", digest(b"only toy data"), None)}
        with patch.object(checker, "hash_bytes", side_effect=AssertionError("link accessed")):
            rows = self.audit(refs, {"item": "loose"})
        self.assertEqual(rows["item"], ("NOT_CHECKED", "LINK_OR_NON_REGULAR"))

    def test_permission_is_not_absence(self):
        refs = {"item": ("exact.txt", digest(b"toy"), None)}
        @contextlib.contextmanager
        def denied(_root, _name):
            raise PermissionError("synthetic denial; message must not be output")
            yield  # pragma: no cover
        self.assertEqual(self.audit(refs, {"item": "loose"}, opener=denied)["item"],
                         ("INACCESSIBLE", "PERMISSION"))

    def test_matching_digest_under_another_name_does_not_match(self):
        (self.root / "renamed.txt").write_bytes(b"good")
        refs = {"item": ("exact.txt", digest(b"good"), None),
                "other": ("other.txt", digest(b"different"), None)}
        names = []
        @contextlib.contextmanager
        def opened(root, name):
            names.append(name)
            with checker.file_handle(root, name) as pair:
                yield pair
        self.assertEqual(self.audit(refs, {"item": "loose"}, opener=opened)["item"],
                         ("NOT_FOUND_IN_SCOPE", "EXACT_LOCAL_FILE_ABSENT"))
        (self.root / "exact.txt").write_bytes(b"different")
        self.assertEqual(self.audit(refs, {"item": "loose"}, opener=opened)["item"],
                         ("HASH_DIFFERENT", "NOT_REFERENCE_BYTES"))
        self.assertEqual(names, ["exact.txt", "exact.txt"])

    def test_equal_digests_keep_names_separate_and_do_not_resolve_duplicate_zip_members(self):
        data = b"same allowed bytes"
        for name in ("a.txt", "b.txt"):
            (self.root / name).write_bytes(data)
        refs = {i: (f"{i}.txt", digest(data), None) for i in ("a", "b", "c")}
        got = self.audit(refs, {"a": "loose", "b": "loose"})
        for i in ("a", "b"):
            self.assertEqual(got[i], ("HASH_MATCH", "REFERENCE_BYTES_ONLY"))
        self.assertEqual(got["c"], ("NOT_CHECKED", "NOT_SELECTED"))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            with zipfile.ZipFile(self.root / "fixture.zip", "w") as pack:
                pack.writestr("member.txt", data)
                pack.writestr("member.txt", data)
        refs["pack"] = ("fixture.zip", digest((self.root / "fixture.zip").read_bytes()), None)
        refs["member"] = ("member.txt", digest(data), "pack")
        self.assertEqual(self.audit(refs, {"member": "zip"})["member"],
                         ("UNKNOWN", "AMBIGUOUS_ZIP_MEMBER"))

if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]], verbosity=2)
