"""No-seed graph fixture for S2; not a dynamical model.
Run: python3 experiments/sandbox/raf-caf-fixture/closure.py
Rule: Hordijk et al. 2018, doi:10.1088/1367-2630/aa9fcd.
Keep catalytic closure, constructive closure, and uncatalyzed starts separate.
Fixture tests a designed X/Y pair; no Yuan state, trajectory, or native kernel.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Reaction:
    name: str
    needs: frozenset
    makes: frozenset
    catalysts: frozenset

def closure(food, reactions, *, require_catalyst=False, basal=()):
    produced, fired = set(food), set()
    while True:
        ready = [r for r in reactions if r.name not in fired
                 and r.needs <= produced
                 and (not require_catalyst or r.catalysts & produced or r.name in basal)]
        if not ready:
            return produced, fired
        for r in ready:
            fired.add(r.name)
            produced.update(r.makes)

def max_raf(food, reactions):
    active = tuple(reactions)
    while active:
        reachable, _ = closure(food, active)
        kept = tuple(r for r in active if r.needs <= reachable and r.catalysts & reachable)
        if kept == active:
            return {r.name for r in kept}
        active = kept
    return set()

def main():
    f = frozenset
    rules = (
        Reaction("make_X", f({"a"}), f({"X"}), f({"Y"})),
        Reaction("make_Y", f({"b"}), f({"Y"}), f({"X"})),
        Reaction("disconnected", f({"Z"}), f({"W"}), f({"X"})),
    )
    food = {"a", "b"}
    pair = {"make_X", "make_Y"}
    assert max_raf(food, rules) == pair
    assert closure(food, rules, require_catalyst=True)[1] == set()
    assert closure(food, rules, require_catalyst=True, basal={"make_X"})[1] == pair
    assert closure(food | {"X"}, rules, require_catalyst=True)[1] == pair
    for name, fired in (
        ("RAF topological", max_raf(food, rules)),
        ("CAF food only", closure(food, rules, require_catalyst=True)[1]),
        ("food plus one basal channel", closure(food, rules, require_catalyst=True, basal={"make_X"})[1]),
    ):
        print(f"{name}: {','.join(sorted(fired)) or '(none)'}")
    print("PASS: distinguish potential mutual catalysis from an accessible start")

if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("run without -O")
    main()
