// P2-1B, deterministic malformed-source and global-completion witnesses.
// No RNG, clock, KMC, or traversal. Never feeds one accepted proposal into a run.
#ifdef NDEBUG
#error keep assertions enabled
#endif
#include "events6.hpp"
#include <cassert>
#include <iostream>
using namespace lhidden;

int main() {
    std::cout << "# L model invalid_sources in_alphabet other rejected_keys ring_keys\n";
    for (int side : {3, 8}) for (Model m : {Model::A, Model::A2, Model::A3}) {
        Lattice l(side);
        int bad = 0, outside = 0, keys = 0, paired = 0;
        auto reject = [&](const MicroState& x, bool outside_alphabet=false) {
            const auto original = x;
            assert(!valid_state(l, x, m));
            ++bad;
            outside += outside_alphabet;
            each_key06(l, [&](Key06 k) {
                const auto e = propose(l, m, x, k);
                assert(!e.valid);
                for (auto b : {Bath25::EQ, Bath25::DRIVE})
                    assert(probability06(l, x, e, b) == 0.);
                ++keys;
            });
            assert(same_state(x, original));
        };
        MicroState bare;
        bare.material.resize(l.N);
        bare.edge_slots.resize(l.edges.size());
        const int a = l.N - 2, b = l.N - 1, c = side + 1;
        bare.material[a] = bare.material[b] = 6;
        auto ring = bare;
        ring.material[0] = ring.material[1] = 6;
        ring.material[side] = ring.material[c] = 8;
        // Top-left 2x2 ring. In L3 the lower-right ring member neighbours a.
        auto edge = [&](int i, int d) {
            int k = l.edge_at[i][d];
            assert(k >= 0 && l.edges[k].i == i);
            return k;
        };
        ring.edge_slots[edge(0, 0)] = SitePair{0, 0};
        ring.edge_slots[edge(0, 3)] = SitePair{1, 0};
        ring.edge_slots[edge(1, 3)] = SitePair{1, 0};
        ring.edge_slots[edge(side, 0)] = SitePair{1, 1};
        assert(valid_state(l, ring, m) && valid_state(l, bare, m));
        // For fixed pivot endpoints and site masks, the external cycle cannot
        // change support, cost, inverse, or the exact target patch for slot 6.
        for (int u = 0; u < 9; ++u) for (Key06 k :
                {Key06{6,a,0,u}, Key06{6,b,2,3*(u%3)+u/3}}) {
            auto e = propose(l, m, bare, k);
            auto f = propose(l, m, ring, k);
            int cap = m == Model::A2 ? 2 : 3;
            assert(e.valid == (u/3 < cap && u%3 < cap) && e.valid == f.valid);
            ++paired;
            if (!e.valid) continue;
            assert(e.reverse == k && f.reverse == k);
            assert(e.proposal_weight == f.proposal_weight && f.proposal_weight == 21);
            assert(!e.delta_energy && !f.delta_energy && !e.delta_K && !f.delta_K);
            auto y = ring;
            y.edge_slots[edge(a, 0)] = SitePair{u/3,u%3};
            assert(same_state(f.target, y));
            auto back = propose(l, m, y, k);
            assert(back.valid && same_state(back.target, ring));
        }
        for (int s : {0, 9, 10, 5, 8, -1, 11}) {
            auto x = ring;
            x.material[0] = s;
            reject(x, s < 0 || s > 10);
        }
        for (int t : {-1, 0, 3}) {
            auto x = ring;
            x.edge_slots[edge(0,3)]->at_i = t;
            reject(x, t < 0 || t > 2);
            auto y = ring;
            y.edge_slots[edge(side,0)]->at_j = t;
            reject(y, t < 0 || t > 2);
        }
        for (int h : {-1,1}) {
            auto x = ring;
            x.material.resize(l.N+h);
            reject(x, true);
            auto y = ring;
            y.edge_slots.resize(int(l.edges.size())+h);
            reject(y, true);
        }
        for (int s : {4,8}) {  // P and A, both facing south; d=3
            auto x = ring;
            x.material[c] = s;
            x.material[c+1] = 6;
            x.edge_slots[edge(c,0)] = SitePair{2,0};
            if (m == Model::A2 || (s == 4 && m == Model::A)) {
                reject(x);
            } else {
                assert(valid_state(l, x, m));
                auto e = propose(l,m,x,{2,c,0,0});
                assert(e.valid == (m == Model::A3));
                if (e.valid) assert(e.target.edge_slots == x.edge_slots);
            }
        }
        assert(keys == bad * 69 * l.N && paired == 18);
        std::cout << side << ' ' << int(m) << ' ' << bad << ' ' << bad-outside
                  << ' ' << outside << ' ' << keys << ' ' << paired << '\n';
    }
}
