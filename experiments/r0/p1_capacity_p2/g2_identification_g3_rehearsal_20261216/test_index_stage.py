#!/usr/bin/env python3
"""Isolated synthetic index release/rollback tests; no external input path.

All catalogue records, page strings and digests are generated in the test. The
only data directory is a newly created TemporaryDirectory. Not a deploy tool.
"""
import contextlib
import fcntl
import hashlib
import json
import os
import re
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

TARGETS = {181: 11, 319: 24, 320: 12}


class Hold(Exception):
    pass


def check(ok, reason):
    if not ok:
        raise Hold(reason)


def canonical(x):
    return json.dumps(x, ensure_ascii=True, sort_keys=True,
                      separators=(",", ":")).encode("ascii")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def file_sha(path):
    return sha(path.read_bytes())


def syn_text(doc, page):
    return f"toybody{doc}p{page} synthetic words only"


def fake_authority():
    forced = {i: "VERIFIED" for i in (181, 319, 320, *range(323, 329))}
    forced[298] = "PENDING"
    pool = iter(["VERIFIED"] * 282 + ["HTML"] * 17 + ["LOCATE"] * 19)
    return [{"id": i, "title": f"toymeta{i}", "status": forced[i] if i in forced else next(pool),
             "source": sha(f"fictional-source:{i}".encode())}
            for i in range(1, 329)]


class Demo:
    def __init__(self, root):
        self.root = root
        self.auth = fake_authority()
        self.authority = root / "toy_authority.json"
        self.authority.write_bytes(canonical(self.auth))
        self.auth_sha = file_sha(self.authority)
        ids = [i for i in range(1, 329) if i not in TARGETS and i != 298][:305]
        baseline = {i: [(1, syn_text(i, 1))] for i in ids}
        self.base = self.make("g0", None, baseline, ())
        self.set_pointer(self.base)

    def path(self, name):
        check(re.fullmatch(r"g[0-9]{1,3}", name), "BAD_TOY_GENERATION")
        return self.root / name

    def seal(self, name):
        # Only test fixtures call this; structured comparisons still run after hashing.
        p = self.path(name)
        o = {"generation": name, "db": file_sha(p / "index.db"),
             "manifest": file_sha(p / "manifest.json")}
        (p / "seal.json").write_bytes(canonical(o))
        return (name, sha(canonical(o)))

    def set_pointer(self, ref):
        # This pointer belongs to the isolated fixture, not a real corpus.
        p = self.root / "CURRENT.next"
        with p.open("wb") as f:
            f.write(canonical(ref))
            f.flush()
            os.fsync(f.fileno())
        os.replace(p, self.root / "CURRENT")
        fd = os.open(self.root, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)

    def current(self):
        return tuple(json.loads((self.root / "CURRENT").read_bytes()))

    @contextlib.contextmanager
    def lock(self):
        with (self.root / "toy.lock").open("a") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(f, fcntl.LOCK_UN)

    def make(self, name, parent, bodies, targets, qa_claims=None):
        p = self.path(name)
        p.mkdir()
        manifest = {"generation": name, "parent": list(parent) if parent else None,
                    "authority": self.auth_sha, "targets": sorted(targets), "qa_claims": qa_claims or {},
                    "documents": [{**d, "blocks": len(bodies.get(d["id"], [])),
                                   "body_digest": sha(canonical(bodies.get(d["id"], [])))}
                                  for d in self.auth]}
        (p / "manifest.json").write_bytes(canonical(manifest))
        with contextlib.closing(sqlite3.connect(p / "index.db")) as c:
            c.execute("PRAGMA foreign_keys=ON")
            c.executescript("""
                CREATE TABLE document(id INTEGER PRIMARY KEY, title TEXT, status TEXT, source TEXT);
                CREATE TABLE chunk(rid INTEGER PRIMARY KEY, id INTEGER NOT NULL REFERENCES document(id),
                                   page INTEGER NOT NULL, text TEXT NOT NULL, UNIQUE(id,page));
                CREATE VIRTUAL TABLE body_fts USING fts5(text);
            """)
            with c:
                for d in self.auth:
                    c.execute("INSERT INTO document VALUES (?,?,?,?)",
                              (d["id"], d["title"], d["status"], d["source"]))
                    for page, text in bodies.get(d["id"], []):
                        row = c.execute("INSERT INTO chunk(id,page,text) VALUES (?,?,?)", (d["id"], page, text))
                        c.execute("INSERT INTO body_fts(rowid,text) VALUES (?,?)", (row.lastrowid, text))
        return self.seal(name)

    def inspect(self, ref):
        name, seal_sha = ref
        p = self.path(name)
        check(file_sha(self.authority) == self.auth_sha, "AUTHORITY_MOVED")
        check(file_sha(p / "seal.json") == seal_sha, "UNSEALED")
        seal = json.loads((p / "seal.json").read_bytes())
        check(seal == {"generation": name, "db": file_sha(p / "index.db"),
                       "manifest": file_sha(p / "manifest.json")}, "MEMBER_CHANGED")
        m = json.loads((p / "manifest.json").read_bytes())
        check(m["generation"] == name and m["authority"] == self.auth_sha, "BINDING_MISMATCH")
        with contextlib.closing(sqlite3.connect((p / "index.db").as_uri() + "?mode=ro&immutable=1", uri=True)) as c:
            check(c.execute("PRAGMA quick_check").fetchall() == [("ok",)], "DB_INTEGRITY")
            check(not c.execute("PRAGMA foreign_key_check").fetchall(), "ORPHAN_CHUNK")
            docs = [tuple(d[k] for k in ("id", "title", "status", "source")) for d in self.auth]
            check(c.execute("SELECT * FROM document ORDER BY id").fetchall() == docs, "DB_AUTHORITY_MISMATCH")
            rows = c.execute("SELECT rid,id,page,text FROM chunk ORDER BY id,page").fetchall()
            fts = c.execute("SELECT rowid,text FROM body_fts ORDER BY rowid").fetchall()
            check(fts == sorted((rid, text) for rid, _, _, text in rows), "FTS_DRIFT")
            bodies = {}
            for rid, doc, page, text in rows:
                check(text.strip(), "EMPTY_BODY_CHUNK")
                hits = c.execute("SELECT rowid FROM body_fts WHERE body_fts MATCH ?",
                                 (f"toybody{doc}p{page}",)).fetchall()
                check(hits == [(rid,)], "BODY_PROBE_WRONG_PAGE")
                bodies.setdefault(doc, []).append((page, text))
            for doc in TARGETS:
                check(not c.execute("SELECT rowid FROM body_fts WHERE body_fts MATCH ?",
                                    (f"toymeta{doc}",)).fetchall(), "METADATA_AS_BODY")
        expect_docs = [{**d, "blocks": len(bodies.get(d["id"], [])),
                        "body_digest": sha(canonical(bodies.get(d["id"], [])))}
                       for d in self.auth]
        check(m["documents"] == expect_docs, "MANIFEST_BODY_MISMATCH")
        return m, bodies

    def qa_claim(self, doc, pages):
        return {"state": "TOY_QA_OK", "source": self.auth[doc - 1]["source"],
                "pages": [page for page, _ in pages], "body_digest": sha(canonical(pages))}

    def stage(self, name, parent, changes):
        check(bool(changes) and set(changes) <= set(TARGETS), "TARGET_SCOPE_DENIED")
        _, bodies = self.inspect(parent)
        for doc, (qa, source, pages) in changes.items():
            check(qa == "TOY_QA_OK", "PAGE_QA_HOLD")
            check(source == self.auth[doc - 1]["source"], "SOURCE_MISMATCH")
            check([page for page, _ in pages] == list(range(1, TARGETS[doc] + 1))
                  and all(text.strip() for _, text in pages), "PAGE_COVERAGE")
            bodies[doc] = pages
        ref = self.make(name, parent, bodies, changes,
                        {str(i): self.qa_claim(i, bodies[i]) for i in changes})
        self.inspect(ref)
        return ref

    def publish(self, parent, candidate, expected_targets):
        with self.lock():
            check(self.current() == parent, "STALE_PARENT")
            _, old = self.inspect(parent)
            manifest, new = self.inspect(candidate)
            check(manifest["parent"] == list(parent), "WRONG_PARENT")
            check(set(expected_targets) <= set(TARGETS), "TARGET_SCOPE_DENIED")
            diff = {i for i in set(old) | set(new) if old.get(i) != new.get(i)}
            check(manifest["targets"] == sorted(expected_targets)
                  and diff == set(expected_targets), "OUT_OF_SCOPE_DELTA")
            for i in expected_targets:
                check([page for page, _ in new.get(i, ())] ==
                      list(range(1, TARGETS[i] + 1)), "PAGE_COVERAGE")
            check(manifest["qa_claims"] == {str(i): self.qa_claim(i, new[i]) for i in expected_targets},
                  "QA_RECEIPT_UNBOUND")
            self.set_pointer(candidate)

    def rollback(self, candidate, parent):
        with self.lock():
            check(self.current() == candidate, "ROLLBACK_POINTER_MOVED")
            # The original stage ref still pins its parent; verify the old view.
            # Keep failed candidate files for diagnosis, even if broken post-switch.
            p = self.path(candidate[0])
            check(file_sha(p / "seal.json") == candidate[1], "ROLLBACK_REF_CHANGED")
            manifest = p / "manifest.json"
            check(file_sha(manifest) == json.loads((p / "seal.json").read_bytes())["manifest"],
                  "ROLLBACK_REF_CHANGED")
            check(json.loads(manifest.read_bytes())["parent"] == list(parent), "WRONG_PARENT")
            self.inspect(parent)
            self.set_pointer(parent)


class SyntheticTests(unittest.TestCase):
    def setUp(self):
        fixture = tempfile.TemporaryDirectory(prefix="yuan-index-SYNTHETIC-")
        self.addCleanup(fixture.cleanup)
        self.d = Demo(Path(fixture.name))

    def change(self, doc, qa="TOY_QA_OK"):
        return (qa, self.d.auth[doc - 1]["source"],
                [(p, syn_text(doc, p)) for p in range(1, TARGETS[doc] + 1)])

    def test_publish_and_rollback_and_pinned_reader(self):
        old = self.d.current()
        new = self.d.stage("g1", old, {319: self.change(319), 320: self.change(320)})
        self.d.publish(old, new, {319, 320})
        m, after = self.d.inspect(self.d.current())
        self.assertEqual(len(m["documents"]), 328)
        self.assertEqual((len(after), sum(map(len, after.values()))), (307, 341))
        self.assertNotIn(181, after)
        self.assertEqual(len(self.d.inspect(old)[1]), 305)  # old reader pinned its generation
        # Simulate a failed downstream consumer self-check, not a DB failure.
        self.d.rollback(new, old)
        self.assertEqual(self.d.current(), old)
        self.assertEqual(len(self.d.inspect(self.d.current())[1]), 305)

    def test_181_uncertain_page8_stays_quarantined(self):
        old = self.d.current()
        with self.assertRaisesRegex(Hold, "PAGE_QA_HOLD"):
            self.d.stage("g1", old, {181: self.change(181, "TOY_PAGE8_FIGURE_REVIEW")})
        self.assertEqual(self.d.current(), old)
        self.assertFalse(self.d.path("g1").exists())

    def test_same_page_count_with_duplicate_and_missing_page_is_rejected(self):
        qa, source, pages = self.change(320)
        pages[8] = pages[7]
        with self.assertRaisesRegex(Hold, "PAGE_COVERAGE"):
            self.d.stage("g1", self.d.base, {320: (qa, source, pages)})

    def test_wrong_source_hash_even_with_good_page_count(self):
        qa, _, pages = self.change(319)
        with self.assertRaisesRegex(Hold, "SOURCE_MISMATCH"):
            self.d.stage("g1", self.d.base, {319: (qa, sha(b"fictional different version"), pages)})

    def test_resealed_bad_manifest_does_not_pass(self):
        new = self.d.stage("g1", self.d.base, {319: self.change(319)})
        p = self.d.path(new[0]) / "manifest.json"
        m = json.loads(p.read_bytes())
        m["documents"][318]["blocks"] = 0
        p.write_bytes(canonical(m))
        bad = self.d.seal(new[0])
        with self.assertRaisesRegex(Hold, "MANIFEST_BODY_MISMATCH"):
            self.d.publish(self.d.base, bad, {319})
        self.assertEqual(self.d.current(), self.d.base)

    def test_missing_qa_receipt_does_not_pass_even_when_manifest_and_fts_agree(self):
        new = self.d.stage("g1", self.d.base, {319: self.change(319)})
        p = self.d.path(new[0]) / "manifest.json"
        m = json.loads(p.read_bytes())
        m["qa_claims"] = {}
        p.write_bytes(canonical(m))
        bad = self.d.seal(new[0])
        with self.assertRaisesRegex(Hold, "QA_RECEIPT_UNBOUND"):
            self.d.publish(self.d.base, bad, {319})
        self.assertEqual(self.d.current(), self.d.base)

    def test_resealed_fts_drift_does_not_pass(self):
        new = self.d.stage("g1", self.d.base, {319: self.change(319)})
        db = self.d.path(new[0]) / "index.db"
        with contextlib.closing(sqlite3.connect(db)) as c, c:
            c.execute("DELETE FROM body_fts WHERE rowid=(SELECT MIN(rid) FROM chunk WHERE id=319)")
        bad = self.d.seal(new[0])
        with self.assertRaisesRegex(Hold, "FTS_DRIFT"):
            self.d.publish(self.d.base, bad, {319})
        self.assertEqual(self.d.current(), self.d.base)

    def test_stale_publish_and_stale_rollback_do_not_replace_newer_pointer(self):
        old = self.d.base
        winner = self.d.stage("g1", old, {319: self.change(319)})
        stale = self.d.stage("g2", old, {320: self.change(320)})
        self.d.publish(old, winner, {319})
        with self.assertRaisesRegex(Hold, "STALE_PARENT"):
            self.d.publish(old, stale, {320})
        later = self.d.stage("g3", winner, {320: self.change(320)})
        self.d.publish(winner, later, {320})
        with self.assertRaisesRegex(Hold, "ROLLBACK_POINTER_MOVED"):
            self.d.rollback(winner, old)
        self.assertEqual(self.d.current(), later)


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("Synthetic harness takes no arguments and accepts no corpus input.")
    unittest.main(verbosity=2)
