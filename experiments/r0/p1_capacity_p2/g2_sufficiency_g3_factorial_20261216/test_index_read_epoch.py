#!/usr/bin/env python3
"""Synthetic reader epochs, held file handles and QA-scope tests. No corpus inputs."""
from dataclasses import dataclass
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path


class Hold(Exception):
    pass


def need(condition, reason):
    if not condition:
        raise Hold(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


@dataclass(frozen=True)
class View:
    epoch: int
    generation: str
    index_sha: str
    manifest: str
    access_epoch: int


def serve(snapshot, held_index, source_manifest, live, *, latest):
    # Snapshot identity is captured from a trusted pointer at request admission.
    need(source_manifest == snapshot.manifest, "MIXED_MANIFEST_ROUTE")
    need(snapshot.access_epoch == live.access_epoch, "ACCESS_EPOCH_RECHECK")
    if latest:
        need(snapshot == live, "OLD_REQUEST_EPOCH")
    held_index.seek(0)
    data = held_index.read()
    need(sha(data) == snapshot.index_sha, "HELD_INDEX_BYTES_MISMATCH")
    return data


@dataclass(frozen=True)
class Review:
    candidate_sha: str
    covered_pages: tuple
    unresolved_zones: tuple
    reviewer: str


@dataclass(frozen=True)
class Grant:
    candidate_sha: str
    release_epoch: int
    authorizer: str


def check_qa_and_release(review, page_count, grant, candidate_sha, target_epoch, principals):
    need(review.candidate_sha == candidate_sha, "QA_WRONG_ARTIFACT")
    need(review.covered_pages == tuple(range(1, page_count + 1))
         and not review.unresolved_zones, "QA_NOT_PAGE_COMPLETE")
    need(grant is not None, "RELEASE_GRANT_ABSENT")
    need(grant.candidate_sha == candidate_sha and grant.release_epoch == target_epoch,
         "RELEASE_GRANT_SCOPE_MISMATCH")
    need(principals[review.reviewer] != principals[grant.authorizer],
         "QA_AND_RELEASE_COMMON_CONTROL")
    return "TOY_BINDING_ONLY"


class SyntheticTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="yuan-content-epoch-TOY-")
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "toyindex"
        self.a = b"fictional index bytes A"
        self.b = b"fictional index bytes B"
        self.first = self.replace(1, "A", self.a)

    def replace(self, epoch, generation, payload, rights=1):
        p = self.path.with_suffix(".next")
        p.write_bytes(payload)
        p.replace(self.path)
        return View(epoch, generation, sha(payload), f"toy-manifest-{generation}", rights)

    def test_pinned_old_request_coherent_and_fresh_request_reads_new_bytes(self):
        with self.path.open("rb") as held:
            second = self.replace(2, "B", self.b)
            self.assertEqual(serve(self.first, held, self.first.manifest, second,
                                   latest=False), self.a)
            with self.assertRaisesRegex(Hold, "OLD_REQUEST_EPOCH"):
                serve(self.first, held, self.first.manifest, second, latest=True)
        with self.path.open("rb") as fresh:
            self.assertEqual(serve(second, fresh, second.manifest, second, latest=True), self.b)

    def test_old_handle_with_new_manifest_is_not_new_body_even_at_same_path(self):
        with self.path.open("rb") as held:
            second = self.replace(2, "B", self.b)
            with self.assertRaisesRegex(Hold, "MIXED_MANIFEST_ROUTE"):
                serve(self.first, held, second.manifest, second, latest=False)
            with self.assertRaisesRegex(Hold, "HELD_INDEX_BYTES_MISMATCH"):
                serve(second, held, second.manifest, second, latest=True)

    def test_identical_restored_bytes_do_not_renew_old_request_epoch(self):
        with self.path.open("rb") as held:
            self.replace(2, "B", self.b)
            restored = self.replace(3, "A", self.a)
            self.assertEqual(restored.index_sha, self.first.index_sha)
            with self.assertRaisesRegex(Hold, "OLD_REQUEST_EPOCH"):
                serve(self.first, held, self.first.manifest, restored, latest=True)
        with self.path.open("rb") as fresh:
            self.assertEqual(serve(restored, fresh, restored.manifest, restored,
                                   latest=True), self.a)

    def test_coherent_pinned_reads_do_not_bypass_access_change(self):
        with self.path.open("rb") as held:
            restricted = View(1, "A", sha(self.a), "toy-manifest-A", 2)
            with self.assertRaisesRegex(Hold, "ACCESS_EPOCH_RECHECK"):
                serve(self.first, held, self.first.manifest, restricted, latest=False)

    def test_corrected_sample_anchors_do_not_attest_all_pages(self):
        sample_sha = sha(b"toy corrected page 6 and page 9 anchors")
        r = Review(sample_sha, (6, 9), ("p6 outside crop", "p9 caption zone"), "qa")
        with self.assertRaisesRegex(Hold, "QA_NOT_PAGE_COMPLETE"):
            check_qa_and_release(r, 11, Grant(sample_sha, 3, "publisher"), sample_sha,
                                 3, {"qa": "toy-Q", "publisher": "toy-P"})

    def test_quality_scope_and_release_grant_are_independent(self):
        body = sha(b"toy pages")
        review = Review(body, (1, 2), (), "qa")
        owners = {"qa": "toy-Q", "publisher": "toy-P", "publisher-alias": "toy-Q"}
        with self.assertRaisesRegex(Hold, "RELEASE_GRANT_ABSENT"):
            check_qa_and_release(review, 2, None, body, 3, owners)
        with self.assertRaisesRegex(Hold, "RELEASE_GRANT_SCOPE_MISMATCH"):
            check_qa_and_release(review, 2, Grant(body, 2, "publisher"), body, 3, owners)
        with self.assertRaisesRegex(Hold, "QA_AND_RELEASE_COMMON_CONTROL"):
            check_qa_and_release(review, 2, Grant(body, 3, "publisher-alias"), body, 3, owners)
        self.assertEqual(check_qa_and_release(review, 2, Grant(body, 3, "publisher"),
                                              body, 3, owners), "TOY_BINDING_ONLY")


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("No arguments: this is only an isolated fixture.")
    unittest.main(verbosity=2)
