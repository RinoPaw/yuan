#include "events01.hpp"
#include <cassert>
#include <iostream>

using namespace lhidden;

static MicroState blank(const Lattice& lat) {
    MicroState x;
    x.material.assign(lat.N, 0);
    x.edge_slots.resize(lat.edges.size());
    return x;
}

int main() {
    const Lattice lat(2);

    // Test 1: Slot 0, move east and reverse.
    {
        MicroState x = blank(lat);
        x.material[0] = 1;

        const Event e = propose_slot01(
            lat, x, Model::A,
            EventKey{0, 0, 0}
        );

        assert(e.valid);
        assert(e.target.material[0] == 0);
        assert(e.target.material[1] == 1);
        assert((e.reverse == EventKey{0, 1, 2}));

        assert_reverse_slot01(lat, x, Model::A, e);
    }

    // Test 2: Slot 1, rotate P from orientation 0 to 1.
    {
        MicroState x = blank(lat);
        x.material[0] = 1;

        const Event e = propose_slot01(
            lat, x, Model::A,
            EventKey{1, 0, 1}
        );

        assert(e.valid);
        assert(e.target.material[0] == 2);
        assert((e.reverse == EventKey{1, 0, 0}));

        assert_reverse_slot01(lat, x, Model::A, e);
    }

    // Test 3: Rotation cannot invalidate an occupied relation.
    {
        MicroState x = blank(lat);

        x.material[0] = 2;
        x.material[1] = 1;

        const int edge_id = lat.edge_at[0][0];
        assert(edge_id >= 0);

        x.edge_slots[edge_id] = SitePair{0, 0};

        assert(valid_state(lat, x, Model::A));

        const Event e = propose_slot01(
            lat, x, Model::A,
            EventKey{1, 0, 0}
        );

        assert(!e.valid);
    }

    // Test 4: Moving a bound endpoint is forbidden.
    {
        MicroState x = blank(lat);

        x.material[0] = 2;
        x.material[1] = 1;

        const int edge_id = lat.edge_at[0][0];

        x.edge_slots[edge_id] = SitePair{0, 0};

        assert(valid_state(lat, x, Model::A));

        const Event e = propose_slot01(
            lat, x, Model::A,
            EventKey{0, 0, 3}
        );

        assert(!e.valid);
    }

    // Test 5: No-op rotation is not an event.
    {
        MicroState x = blank(lat);
        x.material[0] = 1;

        const Event e = propose_slot01(
            lat, x, Model::A,
            EventKey{1, 0, 0}
        );

        assert(!e.valid);
    }

    std::cout << "slot0/slot1 tests: PASS\n";
}