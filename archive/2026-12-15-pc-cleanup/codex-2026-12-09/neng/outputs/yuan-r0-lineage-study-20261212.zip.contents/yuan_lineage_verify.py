"""Verify and summarize the two analyses from an absolute result directory."""

import argparse
from collections import defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path


METRICS = ("aba", "abab", "exact_aba")
SUFFIXES = ("aba", "abab", "exact")


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        yield from csv.DictReader(file)


def key(row):
    return int(row["seed"]), int(row["variant"])


def verify(root, inputs, source):
    reference = {key(row): row for row in rows(root / "worlds.csv")}
    bounds = {key(row): row for row in rows(root / "bounds.csv")}
    expected_cases = {(seed, variant) for seed in range(160, 168) for variant in range(3)}
    assert reference.keys() == bounds.keys() == expected_cases
    checked_inputs = list(rows(root / "input_sha256.csv"))
    assert len(checked_inputs) == 40 and len({row["Name"] for row in checked_inputs}) == 40
    for entry in checked_inputs:
        assert hashlib.sha256((inputs / entry["Name"]).read_bytes()).hexdigest() == entry["Hash"].lower()

    seen = defaultdict(int)
    sums = defaultdict(lambda: [0, 0, 0])
    squares = defaultdict(lambda: [0, 0, 0])
    tails = defaultdict(lambda: [0, 0, 0])
    empirical_ranges = defaultdict(lambda: [10**6, 0])
    possible = {case: (int(row["min_aba"]), int(row["max_aba"])) for case, row in bounds.items()}
    observed = {case: tuple(int(row[f"observed_{s}"]) for s in SUFFIXES) for case, row in reference.items()}
    for row in rows(root / "draws.csv"):
        case = key(row)
        draw = int(row["draw"])
        assert draw == seen[case]
        seen[case] += 1
        values = tuple(int(row[name]) for name in METRICS)
        low, high = possible[case]
        assert low <= values[0] <= high
        empirical = empirical_ranges[case]
        empirical[0] = min(empirical[0], values[0])
        empirical[1] = max(empirical[1], values[0])
        for i, value in enumerate(values):
            sums[case][i] += value
            squares[case][i] += value * value
            tails[case][i] += value >= observed[case][i]

    assert seen.keys() == expected_cases and len(set(seen.values())) == 1
    draws = next(iter(seen.values()))
    assert draws == 32_768
    assert all(tuple(empirical_ranges[case]) == possible[case] for case in expected_cases)
    cases = []
    max_standard_difference = 0.0
    for case, ref in sorted(reference.items()):
        counts = sums[case]
        moments = squares[case]
        expected = tuple(float(ref[f"expected_{s}"]) for s in SUFFIXES)
        means = tuple(count / draws for count in counts)
        for mean, moment, exact in zip(means, moments, expected):
            stderr = math.sqrt(max(0.0, (moment / draws - mean * mean) / (draws - 1)))
            if stderr:
                max_standard_difference = max(max_standard_difference, abs(mean - exact) / stderr)
            assert abs(mean - exact) <= 5 * stderr + 1e-10, (case, mean, exact, stderr)
        cases.append(dict(seed=case[0], variant=case[1], scored=int(ref["scored"]), variable=int(ref["variable"]),
                          observed=observed[case], expected=expected, means=means,
                          upper_tail_draw_counts=tails[case], exact_aba_bounds=possible[case],
                          variable_endings=int(bounds[case]["variable_endings"])))

    aggregates = []
    for variant in range(3):
        subset = [case for case in cases if case["variant"] == variant]
        aggregates.append(dict(
            variant=variant, scored=sum(r["scored"] for r in subset),
            variable=sum(r["variable"] for r in subset), observed_sums=[sum(r["observed"][i] for r in subset) for i in range(3)],
            expected_sums=[sum(r["expected"][i] for r in subset) for i in range(3)],
            exact_aba_bounds=[sum(r["exact_aba_bounds"][i] for r in subset) for i in range(2)],
            variable_endings=sum(r["variable_endings"] for r in subset),
            worlds_with_support=sum(r["scored"] >= 100 and r["variable"] >= 0.10 * r["scored"] for r in subset),
            worlds_above_expectation=sum(r["observed"][0] > r["expected"][0] for r in subset),
        ))
    return dict(
        worlds=8, snapshots_checked=32, records=sum(int(reference[s, 0]["records"]) for s in range(160, 168)),
        births=sum(int(reference[s, 0]["all_births"]) for s in range(160, 168)),
        total_draws=draws * len(expected_cases), max_mc_z=max_standard_difference, aggregates=aggregates, cases=cases,
        code_sha256={name: hashlib.sha256((source / name).read_bytes()).hexdigest() for name in (
            "yuan_lineage_observer.cpp", "yuan_lineage_bounds.cpp", "yuan_lineage_protocol.txt", "yuan_lineage_verify.py")},
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--summary", type=Path, required=True)
    args = parser.parse_args()
    assert all(path.is_absolute() for path in (args.results, args.inputs, args.summary))
    result = verify(args.results, args.inputs, Path(__file__).parent)
    with args.summary.open("x", encoding="utf-8") as file:
        json.dump(result, file, indent=2)
        file.write("\n")
    print(json.dumps({k: v for k, v in result.items() if k != "cases"}, indent=2))
