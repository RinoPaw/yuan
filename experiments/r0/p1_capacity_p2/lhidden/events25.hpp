#pragma once
#include "events01.hpp"
#include <array>
#include <algorithm>
#include <utility>
#include <cassert>
#include <cmath>
#include <stdexcept>

namespace lhidden {

namespace detail25 {

template<class L, class S, class M>
auto legal(const L& l, M m, const S& x, int)
    -> decltype(valid_state(l, m, x)) {
    return valid_state(l, m, x);
}

template<class L, class S, class M>
auto legal(const L& l, M m, const S& x, long)
    -> decltype(valid_state(l, x, m)) {
    return valid_state(l, x, m);
}

template<class L, class S, class M>
auto early(const L& l, M m, const S& x,
           EventKey k, int)
    -> decltype(propose_slot01(l, m, x, k)) {
    return propose_slot01(l, m, x, k);
}

template<class L, class S, class M>
auto early(const L& l, M m, const S& x,
           EventKey k, long)
    -> decltype(propose_slot01(l, x, m, k)) {
    return propose_slot01(l, x, m, k);
}

} // namespace detail25

inline bool bound25(
    const Lattice& l,
    const MicroState& x,
    int i
) {
    for (int d = 0; d < 4; ++d) {
        const int b = l.edge_at[i][d];
        if (b >= 0 && x.edge_slots[b].has_value())
            return true;
    }
    return false;
}

inline bool boundary25(
    const Lattice& l, int i
) {
    for (int d = 0; d < 4; ++d)
        if (l.neighbor[i][d] < 0)
            return true;
    return false;
}

inline bool legal25(
    const Lattice& l,
    Model m,
    const MicroState& x
) {
    return detail25::legal(l, m, x, 0);
}

inline Event propose_slot25(
    const Lattice& l,
    Model m,
    const MicroState& x,
    EventKey key
) {
    Event e{};
    e.key = e.reverse = key;

    if (key.anchor < 0 ||
        key.anchor >= l.N ||
        key.slot < 2 ||
        key.slot > 5 ||
        !legal25(l, m, x))
        return e;

    const int i = key.anchor;
    const int o = key.direction;
    const int s = x.material[i];

    MicroState y = x;
    int q = 0;
    EventKey rev = key;

    switch (key.slot) {

    // Slot 2: spontaneous P <-> A.
    case 2:
        if (o != 0 || !is_material(s))
            return e;

        y.material[i] =
            is_active(s) ? s - 4 : s + 4;

        q = 756;
        break;

    // Slot 3: P + F <-> A + W.
    case 3: {
        if (o < 0 || o >= 4)
            return e;

        const int j = l.neighbor[i][o];

        if (j < 0)
            return e;

        if (s >= 1 && s <= 4 &&
            x.material[j] == 9) {

            y.material[i] = s + 4;
            y.material[j] = 10;

        } else if (is_active(s) &&
                   x.material[j] == 10) {

            y.material[i] = s - 4;
            y.material[j] = 9;

        } else {
            return e;
        }

        q = 189;
        break;
    }

    // Slot 4: boundary exchange.
    case 4:
        if (o < 0 || o > 6 ||
            !boundary25(l, i))
            return e;

        if (s == 0 && o < 6) {

            y.material[i] =
                o < 4 ? o + 1 :
                o == 4 ? 9 : 10;

            rev.direction = 6;

        } else if (
            o == 6 &&
            ((s >= 1 && s <= 4) ||
             s == 9 || s == 10)
        ) {

            if (bound25(l, x, i))
                return e;

            y.material[i] = 0;

            rev.direction =
                s <= 4 ? s - 1 :
                s == 9 ? 4 : 5;

        } else {
            return e;
        }

        q = 108;
        break;

    // Slot 5: C2 coupled conversion and motion.
    // o = 4*df + dv, df != dv.
    case 5: {
        if (o < 0 || o >= 16)
            return e;

        const int df = o / 4;
        const int dv = o % 4;

        if (df == dv)
            return e;

        const int j = l.neighbor[i][df];
        const int k = l.neighbor[i][dv];

        if (j < 0 || k < 0)
            return e;

        // (P,F,0) -> (W,0,A).
        if (s >= 1 && s <= 4 &&
            x.material[j] == 9 &&
            x.material[k] == 0) {

            if (bound25(l, x, i))
                return e;

            y.material[i] = 10;
            y.material[j] = 0;
            y.material[k] = s + 4;

        // (W,0,A) -> (P,F,0).
        } else if (
            s == 10 &&
            x.material[j] == 0 &&
            is_active(x.material[k])
        ) {

            if (bound25(l, x, k))
                return e;

            y.material[i] = x.material[k] - 4;
            y.material[j] = 9;
            y.material[k] = 0;

        } else {
            return e;
        }

        q = 63;
        break;
    }

    default:
        return e;
    }

    // Validate actual endpoint-site identities.
    // A -> P in model A is rejected if site 2
    // is occupied, even when degree <= 2.
    if (!legal25(l, m, y))
        return e;

    e.valid = true;
    e.reverse = rev;
    e.proposal_weight = q;

    e.delta_energy =
        total_energy(l, y) - total_energy(l, x);

    e.delta_K =
        eligible_count(l, y) -
        eligible_count(l, x);

    e.target = std::move(y);

    return e;
}inline Event propose_slot05(
    const Lattice& l,
    Model m,
    const MicroState& x,
    EventKey key
) {
    if (key.slot == 0 || key.slot == 1)
        return detail25::early(l, m, x, key, 0);

    return propose_slot25(l, m, x, key);
}

enum class Bath25 { EQ, DRIVE };

// Inventory: M,F,W,A.
using Counts25 = std::array<int, 4>;

inline Counts25 counts25(
    const MicroState& x
) {
    Counts25 c{};

    for (int s : x.material) {
        c[0] += is_material(s);
        c[1] += s == 9;
        c[2] += s == 10;
        c[3] += is_active(s);
    }

    return c;
}

inline Counts25 delta_counts25(
    const MicroState& x,
    const Event& e
) {
    if (!e.valid)
        throw std::invalid_argument("invalid event");

    const auto a = counts25(x);
    const auto b = counts25(e.target);

    return {
        b[0] - a[0],
        b[1] - a[1],
        b[2] - a[2],
        b[3] - a[3]
    };
}

inline int work25(
    const MicroState& x,
    const Event& e,
    Bath25 bath
) {
    if (!e.valid)
        throw std::invalid_argument("invalid event");

    if (e.key.slot != 4)
        return 0;

    const auto d = delta_counts25(x, e);

    return -20*d[0]
        + (bath == Bath25::DRIVE ? 24 : 6)*d[1]
        + (bath == Bath25::DRIVE ? -12 : 6)*d[2];
}

inline double z25(
    const MicroState& x,
    const Event& e,
    Bath25 bath
) {
    return (e.delta_energy -
            work25(x, e, bath))/20.0
           + e.delta_K*std::log(2.0);
}

inline double acceptance25(
    const MicroState& x,
    const Event& e,
    Bath25 bath
) {
    return std::exp(
        -std::max(0.0, z25(x, e, bath))
    );
}

inline void assert_reverse25(
    const Lattice& l,
    Model m,
    const MicroState& x,
    const Event& e
) {
    assert(e.valid);

    const auto r = propose_slot25(
        l, m, e.target, e.reverse
    );

    assert(r.valid);
    assert(r.key == e.reverse);
    assert(r.reverse == e.key);
    assert(same_state(r.target, x));

    // Slots 2-5 may not change binding identities.
    assert(e.target.edge_slots == x.edge_slots);

    assert(e.proposal_weight ==
           r.proposal_weight);

    assert(e.delta_energy ==
           -r.delta_energy);

    assert(e.delta_K == -r.delta_K);

    const auto d = delta_counts25(x, e);
    const auto dr = delta_counts25(e.target, r);

    for (int k = 0; k < 4; ++k)
        assert(d[k] == -dr[k]);

    // Independent event-source bookkeeping.
    const int s = x.material[e.key.anchor];

    const int C =
        e.key.slot == 3 || e.key.slot == 5
        ? ((s >= 1 && s <= 4) ? 1 : -1)
        : 0;

    const int S =
        e.key.slot == 2
        ? (is_active(s) ? -1 : 1)
        : 0;

    const Counts25 X =
        e.key.slot == 4 ? d : Counts25{};

    assert(d[0] == X[0]);
    assert(d[1] == X[1] - C);
    assert(d[2] == X[2] + C);
    assert(d[3] == C + S);

    if (e.key.slot == 4) {
        assert(
            std::abs(d[0]) +
            std::abs(d[1]) +
            std::abs(d[2]) == 1
        );
    }

    for (auto bath : {Bath25::EQ, Bath25::DRIVE}) {

        assert(
            work25(x, e, bath) ==
            -work25(e.target, r, bath)
        );

        const double z = z25(x, e, bath);
        const double zr = z25(e.target, r, bath);

        assert(std::abs(z + zr) <= 1e-12);

        const double a =
            acceptance25(x, e, bath);

        const double ar =
            acceptance25(e.target, r, bath);

        assert(a > 0 && a <= 1);
        assert(ar > 0 && ar <= 1);

        assert(
            std::abs(
                std::log(a) -
                std::log(ar) + z
            ) <= 1e-12
        );
    }
}

} // namespace lhidden