import {test} from "node:test";
import assert from "node:assert/strict";
import {assess} from "./synthetic-handoff.mjs";

const base = [
  ["seed","E0","E"], ["seed","C0","C"], ["seed","G0","G"],
  ["express","E0","G0","E1","E"], ["remove","E0"],
  ["express","E1","G0","C1","C"], ["copy","C1","G0","G1","G"],
  ["express","E1","G1","E2","E"]
];
const swap = (i, row) => base.map((r,j) => j === i ? row : r);
const insert = (i, row) => [...base.slice(0,i), row, ...base.slice(i)];

for (const [label, rows, expected] of [
  // The seven original examples.
  ["native", base, "WITNESS"],
  ["external E", swap(3, ["feed","E1","E"]), "NOT_OBSERVED"],
  ["founder C copies", swap(6, ["copy","C0","G0","G1","G"]), "NOT_OBSERVED"],
  ["copied G never read", swap(7, ["express","E1","G0","E2","E"]), "NOT_OBSERVED"],
  ["rejected only", swap(7, ["reject","E1","G1"]), "NOT_OBSERVED"],
  ["missing birth", swap(3, null), "UNKNOWN"],
  ["actor removed", insert(5, ["remove","E1"]), "UNKNOWN"],
  // Same type, different instance or event order.
  ["one founder remains", insert(1, ["seed","E9","E"]), "NOT_OBSERVED"],
  ["all founders leave", [["seed","E9","E"], ...insert(5, ["remove","E9"])], "WITNESS"],
  ["C born before removal", [...base.slice(0,4),base[5],base[4],...base.slice(6)], "NOT_OBSERVED"],
  ["late seed", insert(5, ["seed","E9","E"]), "UNKNOWN"],
  ["reuse after death", swap(7, ["express","E1","G1","E0","E"]), "UNKNOWN"],
  ["malformed suffix", [...base, null], "UNKNOWN"],
  ["missing product", swap(7, ["express","E1","G1"]), "UNKNOWN"],
  ["no history", [], "UNKNOWN"]
]) {
  test(label, () => assert.equal(assess(rows), expected));
}

// An absent ID must never join a birth to a later read via a shared Map key.
for (const id of ["E0", "E1", "C1", "G1", "E2"]) {
  test("invalid identity for " + id, () => {
    for (const missing of [null, undefined, "", "   "]) {
      const rows = base.map(row => row.map(value => value === id ? missing : value));
      assert.equal(assess(rows), "UNKNOWN");
    }
  });
}
