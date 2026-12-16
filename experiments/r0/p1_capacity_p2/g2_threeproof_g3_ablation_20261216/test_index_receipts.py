#!/usr/bin/env python3
"""In-memory QA, generation cache and publication-fence fixtures. No file inputs."""
import hashlib
import json
import sys
import unittest
from dataclasses import dataclass


def tag(x):
    return hashlib.sha256(json.dumps(x, separators=(",", ":")).encode()).hexdigest()


class StopPlan(Exception):
    pass


def need(ok, reason):
    if not ok:
        raise StopPlan(reason)


# Fake label, edition fingerprint, ordered page coverage, body fingerprint, parser, scope.
r319 = ("toy-319", "source-v1-319", (1, 2), "body-v1-319", "parser-v1", "private-toy")
r320 = ("toy-320", "source-v1-320", (1, 2), "body-v1-320", "parser-v1", "private-toy")
later319 = (*r319[:3], "body-v2-319", *r319[4:])
reviews = (("reviewer-red", r319), ("reviewer-blue", r320))


@dataclass(frozen=True)
class Build:
    generation: str
    rows: tuple

    def meta(self):
        return self.generation, tuple((row[0], row[1]) for row in self.rows)

    def body(self):
        return self.generation, tuple((row[0], row[2], row[3], row[4], row[5]) for row in self.rows)

    def digest(self):
        return tag((self.generation, self.rows))


class Desk:
    domain = "toy-canonical-coordinator"
    scope = "toy-private-corpus/current"

    def __init__(self):
        self.epoch = 0
        self.generation = "toy-base"
        self.fence = 0

    def pointer(self):
        return self.epoch, self.generation

    def grant(self):
        self.fence += 1
        return self.domain, self.scope, self.fence

    def roll_back(self, old_generation):
        # Content may recur, the publication revision cannot.
        self.epoch += 1
        self.generation = old_generation

    def release(self, read_parent, lock_ack, build, qa, assembly_ref):
        domain, scope, token = lock_ack
        need((domain, scope) == (self.domain, self.scope), "LOCK_ACK_WRONG_DOMAIN")
        need(token == self.fence and token > 0, "STALE_FENCE")
        need(read_parent == self.pointer(), "PARENT_EPOCH_CHANGED")
        need(len({reviewer for reviewer, _ in qa}) == len(qa), "NOT_SEPARATE_TOY_REVIEW")
        need(tuple(row for _, row in qa) == build.rows, "DOC_QA_SCOPE_MISMATCH")
        # Trusted immutable assembly record in this toy, not a caller 'pass=true'.
        need(assembly_ref == (read_parent, build.digest()), "ASSEMBLY_NOT_BOUND")
        self.generation = build.digest()
        self.epoch += 1


def checked_read(build, cached_meta, cached_body):
    need(cached_meta[0] == cached_body[0] == build.generation, "CACHE_GENERATION_MISMATCH")
    # The label alone is not a fingerprint of the material actually consumed.
    need(tag(cached_meta) == tag(build.meta()) and tag(cached_body) == tag(build.body()),
         "CACHE_DIGEST_MISMATCH")
    return tuple(row[0] for row in cached_body[1])


class Fixtures(unittest.TestCase):
    def setUp(self):
        self.d = Desk()
        self.p = self.d.pointer()
        self.good = Build("toy-new", (r319, r320))
        self.other = Build("toy-other", (later319, r320))

    def test_individual_review_can_feed_fresh_assembly(self):
        self.d.release(self.p, self.d.grant(), self.good, reviews, (self.p, self.good.digest()))
        self.assertEqual(self.d.pointer(), (1, self.good.digest()))
        self.assertEqual(checked_read(self.good, self.good.meta(), self.good.body()),
                         ("toy-319", "toy-320"))

    def test_two_individual_reviews_do_not_approve_assembly(self):
        with self.assertRaisesRegex(StopPlan, "ASSEMBLY_NOT_BOUND"):
            self.d.release(self.p, self.d.grant(), self.good, reviews, None)

    def test_later_body_cannot_borrow_previous_document_review(self):
        with self.assertRaisesRegex(StopPlan, "DOC_QA_SCOPE_MISMATCH"):
            self.d.release(self.p, self.d.grant(), self.other, reviews, (self.p, self.other.digest()))

    def test_same_count_cache_from_wrong_generation_or_relabel(self):
        self.assertEqual(len(self.good.body()[1]), len(self.other.body()[1]))
        with self.assertRaisesRegex(StopPlan, "CACHE_GENERATION_MISMATCH"):
            checked_read(self.good, self.good.meta(), self.other.body())
        with self.assertRaisesRegex(StopPlan, "CACHE_DIGEST_MISMATCH"):
            checked_read(self.good, self.good.meta(), (self.good.generation, self.other.body()[1]))

    def test_local_ack_is_not_authority_lock(self):
        local_cache_ack_a = ("toy-cache-A", self.d.scope, 1)
        local_cache_ack_b = ("toy-cache-B", self.d.scope, 1)
        self.d.grant()  # both local ACK strings may display token 1 as well
        for ack in (local_cache_ack_a, local_cache_ack_b):
            with self.assertRaisesRegex(StopPlan, "LOCK_ACK_WRONG_DOMAIN"):
                self.d.release(self.p, ack, self.good, reviews, (self.p, self.good.digest()))

    def test_reissued_lease_blocks_stale_writer_without_pointer_change(self):
        old_ack = self.d.grant()
        self.d.grant()
        self.assertEqual(self.d.pointer(), self.p)
        with self.assertRaisesRegex(StopPlan, "STALE_FENCE"):
            self.d.release(self.p, old_ack, self.good, reviews, (self.p, self.good.digest()))

    def test_same_content_after_rollback_is_not_same_parent_revision(self):
        self.d.release(self.p, self.d.grant(), self.good, reviews, (self.p, self.good.digest()))
        self.d.roll_back(self.p[1])
        self.assertEqual(self.d.pointer()[1], self.p[1])
        with self.assertRaisesRegex(StopPlan, "PARENT_EPOCH_CHANGED"):
            self.d.release(self.p, self.d.grant(), self.good, reviews, (self.p, self.good.digest()))


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("Pure fictional in-memory tests; no arguments accepted.")
    unittest.main(verbosity=2)
