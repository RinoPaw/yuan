#pragma once
#include "events25.hpp"
#include <cstdint>
#include <random>

namespace lhidden {

struct Key06 {
    int slot = 7;
    int anchor = 0;
    int direction = 0;
    int u = 0;

    bool operator==(const Key06& r) const {
        return slot == r.slot &&
               anchor == r.anchor &&
               direction == r.direction &&
               u == r.u;
    }
};

struct Event06 {
    bool valid = false;
    Key06 key{}, reverse{};

    int proposal_weight = 0;
    int delta_energy = 0;
    int delta_K = 0;

    MicroState target;
};

inline constexpr std::array<int,8> weights06{
    189,189,756,189,108,63,21,0
};

inline std::int64_t denominator06(
    const Lattice& l
) {
    return 8LL*l.N*84*9;
}

inline int ports06(Model m, int s) {
    if (!is_material(s)) return 0;
    if (m == Model::A2) return 2;
    if (m == Model::A3) return 3;
    return 2 + is_active(s);
}

inline bool free06(
    const Lattice& l,
    const MicroState& x,
    int i,
    int a
) {
    for (int d = 0; d < 4; ++d) {
        int b = l.edge_at[i][d];

        if (b < 0 || !x.edge_slots[b])
            continue;

        const auto& p = *x.edge_slots[b];

        int used = l.edges[b].i == i
            ? p.at_i : p.at_j;

        if (used == a)
            return false;
    }

    return true;
}

inline Event06 propose(
    const Lattice& l,
    Model m,
    const MicroState& x,
    Key06 k
) {
    Event06 e{};
    e.key = e.reverse = k;

    if (k.slot < 0 || k.slot > 6 ||
        k.anchor < 0 || k.anchor >= l.N ||
        x.material.size() != std::size_t(l.N) ||
        x.edge_slots.size() != l.edges.size())
        return e;

    const int i = k.anchor;
    const int d = k.direction;

    // Slots 0-5: existing validated implementation.
    if (k.slot < 6) {
        if (k.u != 0) return e;

        if (k.slot == 2 && d != 0)
            return e;

        if (k.slot == 4 && (d < 0 || d >= 7))
            return e;

        if (k.slot == 5 &&
            (d < 0 || d >= 16 || d/4 == d%4))
            return e;

        if ((k.slot == 0 ||
             k.slot == 1 ||
             k.slot == 3) &&
            (d < 0 || d >= 4))
            return e;

        auto old = propose_slot05(
            l,m,x,{k.slot,i,d}
        );

        if (!old.valid)
            return e;

        e.valid = true;

        e.reverse = {
            old.reverse.slot,
            old.reverse.anchor,
            old.reverse.direction,
            0
        };

        e.proposal_weight = old.proposal_weight;
        e.delta_energy = old.delta_energy;
        e.delta_K = old.delta_K;
        e.target = std::move(old.target);

        return e;
    }

    // Slot 6: concrete endpoint-site pair.
    if (d < 0 || d >= 4 ||
        k.u < 0 || k.u >= 9)
        return e;

    const int j = l.neighbor[i][d];
    const int b = l.edge_at[i][d];

    if (j < 0 || b < 0)
        return e;

    const int si = x.material[i];
    const int sj = x.material[j];

    // Geometrical contact.
    if (!is_material(si) ||
        !is_material(sj) ||
        (si-1)%4 == d ||
        (sj-1)%4 == (d+2)%4)
        return e;

    const int a = k.u/3;
    const int c = k.u%3;

    if (a >= ports06(m,si) ||
        c >= ports06(m,sj))
        return e;

    const auto& edge = l.edges[b];
    const bool canonical = edge.i == i;

    // Convert anchor-relative sites to canonical
    // edge endpoint ordering.
    const SitePair pair = canonical
        ? SitePair{a,c}
        : SitePair{c,a};

    if (x.edge_slots[b]) {

        // Only the actual occupied pair may unbind.
        if (!(*x.edge_slots[b] == pair))
            return e;

    } else {

        // Both specific sites must be free.
        if (!free06(l,x,i,a) ||
            !free06(l,x,j,c))
            return e;
    }

    if (!legal25(l,m,x))
        return e;

    MicroState y = x;

    if (y.edge_slots[b])
        y.edge_slots[b].reset();
    else
        y.edge_slots[b] = pair;

    if (!legal25(l,m,y))
        return e;

    e.valid = true;
    e.proposal_weight = 21;

    // Frozen P2 model: J_b = 0.
    e.delta_energy = 0;
    e.delta_K = 0;

    e.target = std::move(y);

    // Reverse uses exactly the same key.
    return e;
}template<class F>
void each_key06(const Lattice& l,F&& visit) {
    for (int i = 0; i < l.N; ++i) {

        for (int s : {0,1,3})
            for (int d = 0; d < 4; ++d)
                visit(Key06{s,i,d,0});

        visit(Key06{2,i,0,0});

        for (int o = 0; o < 7; ++o)
            visit(Key06{4,i,o,0});

        for (int o = 0; o < 16; ++o)
            if (o/4 != o%4)
                visit(Key06{5,i,o,0});

        for (int d = 0; d < 4; ++d)
            for (int u = 0; u < 9; ++u)
                visit(Key06{6,i,d,u});

        visit(Key06{7,i,0,0});
    }
}

template<class RNG>
Key06 sample_key06(
    const Lattice& l,
    RNG& rng
) {
    auto draw = [&](int n) {
        return std::uniform_int_distribution<int>(
            0,n-1
        )(rng);
    };

    Key06 k;

    k.anchor = draw(l.N);
    k.slot = draw(8);

    switch (k.slot) {

    case 0:
    case 1:
    case 3:
        k.direction = draw(4);
        break;

    case 4:
        k.direction = draw(7);
        break;

    case 5: {
        int o = draw(12);
        int df = o/3;
        int dv = o%3;

        if (dv >= df) ++dv;

        k.direction = 4*df + dv;
        break;
    }

    case 6:
        k.direction = draw(4);
        k.u = draw(9);
        break;

    default:
        break;
    }

    return k;
}

inline int work06(
    const MicroState& x,
    const Event06& e,
    Bath25 bath
) {
    if (!e.valid)
        throw std::invalid_argument("invalid event");

    if (e.key.slot != 4)
        return 0;

    const int i = e.key.anchor;

    auto mu = [&](int s) {
        if (is_material(s)) return -20;

        if (s == 9)
            return bath == Bath25::DRIVE ? 24 : 6;

        if (s == 10)
            return bath == Bath25::DRIVE ? -12 : 6;

        return 0;
    };

    return mu(e.target.material[i])
         - mu(x.material[i]);
}

inline double z06(
    const MicroState& x,
    const Event06& e,
    Bath25 bath
) {
    return (e.delta_energy -
            work06(x,e,bath))/20.0
         + e.delta_K*std::log(2.0);
}

inline double probability06(
    const Lattice& l,
    const MicroState& x,
    const Event06& e,
    Bath25 bath
) {
    if (!e.valid)
        return 0.0;

    return double(e.proposal_weight) /
           denominator06(l)
         * std::exp(
               -std::max(0.0,z06(x,e,bath))
           );
}

} // namespace lhidden