#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstddef>
#include <optional>
#include <stdexcept>
#include <utility>
#include <vector>

namespace lhidden {

enum class Model { A, A2, A3 };

inline bool is_material(int s) {
    return 1 <= s && s <= 8;
}

inline bool is_active(int s) {
    return 5 <= s && s <= 8;
}

inline int orientation(int s) {
    if (!is_material(s))
        throw std::invalid_argument("orientation requires material");
    return (s - 1) % 4;
}

inline int capacity(int s, Model model) {
    if (!is_material(s)) return 0;

    switch (model) {
        case Model::A:
            return is_active(s) ? 3 : 2;
        case Model::A2:
            return 2;
        case Model::A3:
            return 3;
    }

    throw std::invalid_argument("unknown model");
}

struct Edge {
    int id;
    int i;
    int j;
    int direction;
};

class Lattice {
public:
    static constexpr std::array<int, 4> opposite{{2, 3, 0, 1}};

    int L;
    int N;

    std::vector<std::array<int, 4>> neighbor;
    std::vector<std::array<int, 4>> edge_at;
    std::vector<Edge> edges;

    explicit Lattice(int side)
        : L(side), N(side * side),
          neighbor(N), edge_at(N) {

        if (side < 2)
            throw std::invalid_argument("L must be >= 2");

        constexpr int dx[4] = {1, 0, -1, 0};
        constexpr int dy[4] = {0, -1, 0, 1};

        for (int i = 0; i < N; ++i) {
            edge_at[i].fill(-1);

            const int x = i % L;
            const int y = i / L;

            for (int d = 0; d < 4; ++d) {
                const int xx = x + dx[d];
                const int yy = y + dy[d];

                neighbor[i][d] =
                    (0 <= xx && xx < L &&
                     0 <= yy && yy < L)
                    ? yy * L + xx : -1;
            }
        }

        // Canonical edges: east(0) and south(3).
        for (int i = 0; i < N; ++i) {
            for (int d : {0, 3}) {
                const int j = neighbor[i][d];
                if (j < 0) continue;

                const int id =
                    static_cast<int>(edges.size());

                edges.push_back({id, i, j, d});

                edge_at[i][d] = id;
                edge_at[j][opposite[d]] = id;
            }
        }
    }
};

struct SitePair {
    int at_i;
    int at_j;

    bool operator==(const SitePair& other) const {
        return at_i == other.at_i &&
               at_j == other.at_j;
    }

    bool operator!=(const SitePair& other) const {
        return !(*this == other);
    }
};

struct MicroState {
    // 0=empty
    // 1..4=P orientations
    // 5..8=A orientations
    // 9=F
    // 10=W
    std::vector<int> material;

    // Indexed by canonical spatial edge ID.
    // nullopt = no relationship.
    std::vector<std::optional<SitePair>> edge_slots;
};inline bool contact(int a, int b, int direction) {
    return is_material(a) &&
           is_material(b) &&
           orientation(a) != direction &&
           orientation(b) != Lattice::opposite[direction];
}

inline bool valid_state(
    const Lattice& lat,
    const MicroState& x,
    Model model
) {
    if (static_cast<int>(x.material.size()) != lat.N)
        return false;

    if (static_cast<int>(x.edge_slots.size()) !=
        static_cast<int>(lat.edges.size()))
        return false;

    for (int s : x.material) {
        if (s < 0 || s > 10)
            return false;
    }

    std::vector<std::array<bool, 3>> used(lat.N);

    for (auto& row : used)
        row.fill(false);

    for (const Edge& e : lat.edges) {
        const auto& pair = x.edge_slots[e.id];

        if (!pair)
            continue;

        if (!contact(
            x.material[e.i],
            x.material[e.j],
            e.direction
        ))
            return false;

        const int vi = capacity(x.material[e.i], model);
        const int vj = capacity(x.material[e.j], model);

        if (pair->at_i < 0 || pair->at_i >= vi)
            return false;

        if (pair->at_j < 0 || pair->at_j >= vj)
            return false;

        if (used[e.i][pair->at_i] ||
            used[e.j][pair->at_j])
            return false;

        used[e.i][pair->at_i] = true;
        used[e.j][pair->at_j] = true;
    }

    return true;
}

inline int site_energy(int s) {
    if (is_active(s)) return 12;
    if (s == 10) return -4;
    return 0;
}

inline int pair_energy(int a, int b, int direction) {
    if (is_material(a) && is_material(b)) {
        return -3 - (
            contact(a, b, direction)
            ? 13 + 12 * (is_active(a) && is_active(b))
            : 0
        );
    }

    if (
        (is_material(a) && (b == 9 || b == 10)) ||
        (is_material(b) && (a == 9 || a == 10))
    )
        return -2;

    return 0;
}

inline int total_energy(
    const Lattice& lat,
    const MicroState& x
) {
    int result = 0;

    for (int s : x.material)
        result += site_energy(s);

    for (const Edge& e : lat.edges) {
        result += pair_energy(
            x.material[e.i],
            x.material[e.j],
            e.direction
        );
    }

    return result;
}

// K = number of geometrically eligible material-material edges.
inline int eligible_count(
    const Lattice& lat,
    const MicroState& x
) {
    int result = 0;

    for (const Edge& e : lat.edges) {
        result += contact(
            x.material[e.i],
            x.material[e.j],
            e.direction
        ) ? 1 : 0;
    }

    return result;
}struct EventKey {
    int slot;
    int anchor;
    int direction;

    bool operator==(const EventKey& other) const {
        return slot == other.slot &&
               anchor == other.anchor &&
               direction == other.direction;
    }

    bool operator!=(const EventKey& other) const {
        return !(*this == other);
    }
};

struct Event {
    bool valid = false;

    EventKey key{-1, -1, -1};
    EventKey reverse{-1, -1, -1};

    int proposal_weight = 0;
    int delta_energy = 0;
    int delta_K = 0;

    MicroState target;
};

inline Event propose_slot01(
    const Lattice& lat,
    const MicroState& x,
    Model model,
    EventKey key
) {
    Event out;
    out.key = key;

    if (!valid_state(lat, x, model))
        return out;

    if (key.slot != 0 && key.slot != 1)
        return out;

    if (key.anchor < 0 || key.anchor >= lat.N)
        return out;

    if (key.direction < 0 || key.direction >= 4)
        return out;

    out.target = x;
    out.proposal_weight = 189;

    // Slot 0: any occupant (material or F/W) moves into an adjacent empty node.
    if (key.slot == 0) {
        const int i = key.anchor;
        const int d = key.direction;
        const int j = lat.neighbor[i][d];

        if (j < 0 || x.material[i] == 0 ||
            x.material[j] != 0)
            return Event{};

        out.target.material[i] = 0;
        out.target.material[j] = x.material[i];

        out.reverse = EventKey{
            0, j, Lattice::opposite[d]
        };
    }

    // Slot 1: material changes orientation.
    else {
        const int i = key.anchor;
        const int old_s = x.material[i];

        if (!is_material(old_s))
            return Event{};

        const int new_s =
            (is_active(old_s) ? 5 : 1) + key.direction;

        if (new_s == old_s)
            return Event{};

        out.target.material[i] = new_s;

        out.reverse = EventKey{
            1, i, orientation(old_s)
        };
    }

    // Existing relations and their endpoint-local site
    // assignments must survive the event unchanged.
    if (!valid_state(lat, out.target, model))
        return Event{};

    out.delta_energy =
        total_energy(lat, out.target) -
        total_energy(lat, x);

    out.delta_K =
        eligible_count(lat, out.target) -
        eligible_count(lat, x);

    out.valid = true;
    return out;
}

inline bool same_state(
    const MicroState& a,
    const MicroState& b
) {
    return a.material == b.material &&
           a.edge_slots == b.edge_slots;
}

inline void assert_reverse_slot01(
    const Lattice& lat,
    const MicroState& source,
    Model model,
    const Event& forward
) {
    assert(forward.valid);

    const Event reverse = propose_slot01(
        lat,
        forward.target,
        model,
        forward.reverse
    );

    assert(reverse.valid);
    assert(same_state(reverse.target, source));

    assert(reverse.reverse == forward.key);

    assert(
        reverse.proposal_weight ==
        forward.proposal_weight
    );

    assert(
        reverse.delta_energy ==
        -forward.delta_energy
    );

    assert(
        reverse.delta_K ==
        -forward.delta_K
    );
}

} // namespace lhidden