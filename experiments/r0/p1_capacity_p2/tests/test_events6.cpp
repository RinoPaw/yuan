#include "events6.hpp"
#include <iostream>
#include <iomanip>
#include <string>

using namespace lhidden;
using U = std::uint64_t;

int vc(Model m,int s) {
    if (s < 1 || s > 8) return 0;

    return m == Model::A2 ? 2 :
           m == Model::A3 ? 3 :
           (s > 4 ? 3 : 2);
}

bool geom(int a,int b,int d) {
    return a >= 1 && a <= 8 &&
           b >= 1 && b <= 8 &&
           (a-1)%4 != d &&
           (b-1)%4 != (d+2)%4;
}

struct Audit {
    U micro = 0;
    U macro = 0;
    U keys = 0;

    std::array<U,7> n{};

    U birth = 0;
    U death = 0;

    int qmax = 0;
    double residual = 0;
};

// Enumerate all microstates for one material grid.
template<class F>
void states(
    const Lattice& l,
    Model m,
    MicroState& x,
    int b,
    std::array<int,4>& used,
    int mask,
    F& visit
) {
    if (b == int(l.edges.size())) {
        visit(x,used,mask);
        return;
    }

    const auto& ed = l.edges[b];
    const int i = ed.i;
    const int j = ed.j;

    // First: this edge is absent.
    x.edge_slots[b].reset();

    states(
        l,m,x,b+1,used,mask,visit
    );

    if (!geom(
        x.material[i],
        x.material[j],
        ed.direction
    )) return;

    // Then: all injective endpoint-site assignments.
    for (int a = 0;
         a < vc(m,x.material[i]); ++a) {

        for (int c = 0;
             c < vc(m,x.material[j]); ++c) {

            if ((used[i] & (1<<a)) ||
                (used[j] & (1<<c)))
                continue;

            x.edge_slots[b] = SitePair{a,c};

            used[i] |= 1<<a;
            used[j] |= 1<<c;

            states(
                l,m,x,b+1,used,
                mask|(1<<b),visit
            );

            used[i] ^= 1<<a;
            used[j] ^= 1<<c;
        }
    }

    x.edge_slots[b].reset();
}

bool expected6(
    const Lattice& l,
    Model m,
    const MicroState& x,
    const std::array<int,4>& used,
    Key06 k
) {
    int i = k.anchor;
    int j = l.neighbor[i][k.direction];

    if (j < 0 || !geom(
        x.material[i],
        x.material[j],
        k.direction
    )) return false;

    int a = k.u/3;
    int c = k.u%3;

    if (a >= vc(m,x.material[i]) ||
        c >= vc(m,x.material[j]))
        return false;

    int b = l.edge_at[i][k.direction];

    if (!x.edge_slots[b]) {
        return !(used[i] & (1<<a)) &&
               !(used[j] & (1<<c));
    }

    auto p = *x.edge_slots[b];

    return l.edges[b].i == i
        ? p.at_i == a && p.at_j == c
        : p.at_i == c && p.at_j == a;
}

bool expected05(
    const Lattice& l,
    Model m,
    const MicroState& x,
    const std::array<int,4>& used,
    Key06 k
) {
    const int i = k.anchor;
    const int d = k.direction;
    const int s = x.material[i];

    const bool P = s >= 1 && s <= 4;
    const bool A = s >= 5 && s <= 8;

    // True microscopic site-2 closure gate.
    const bool flip =
        P || (A && (m != Model::A ||
                    !(used[i] & 4)));

    switch (k.slot) {

    case 0: {
        const int j = l.neighbor[i][d];

        return j >= 0 &&
               s != 0 &&
               x.material[j] == 0 &&
               !used[i];
    }

    case 1: {
        if (!(P || A) || (s-1)%4 == d)
            return false;

        for (int h = 0; h < 4; ++h) {
            const int b = l.edge_at[i][h];

            if (b >= 0 &&
                x.edge_slots[b] &&
                h == d)
                return false;
        }

        return true;
    }

    case 2:
        return flip;

    case 3: {
        const int j = l.neighbor[i][d];

        return j >= 0 && flip &&
            ((P && x.material[j] == 9) ||
             (A && x.material[j] == 10));
    }

    case 4:
        // Every L2 site is on the boundary.
        return (s == 0 && d < 6) ||
               (d == 6 && !used[i] &&
                (P || s == 9 || s == 10));

    case 5: {
        const int j = l.neighbor[i][d/4];
        const int h = l.neighbor[i][d%4];

        if (j < 0 || h < 0)
            return false;

        int f = x.material[j];
        int a = x.material[h];

        return
            (P && f == 9 &&
             a == 0 && !used[i])
            ||
            (s == 10 && f == 0 &&
             a >= 5 && a <= 8 &&
             !used[h]);
    }

    default:
        return false;
    }
}void audit_state(
    const Lattice& l,
    Model m,
    const MicroState& x,
    const std::array<int,4>& used,
    Audit& out
) {
    ++out.micro;

    assert(legal25(l,m,x));

    const int E = total_energy(l,x);
    const int K = eligible_count(l,x);

    const auto cx = counts25(x);

    int qsum = 0;

    each_key06(l,[&](Key06 k) {

        ++out.keys;

        auto e = propose(l,m,x,k);

        if (k.slot < 6)
            assert(
                e.valid ==
                expected05(l,m,x,used,k)
            );

        if (k.slot == 6)
            assert(
                e.valid ==
                expected6(l,m,x,used,k)
            );

        if (k.slot == 7)
            assert(!e.valid);

        if (!e.valid)
            return;

        ++out.n[k.slot];
        qsum += e.proposal_weight;

        assert(e.key == k);

        assert(
            e.proposal_weight ==
            weights06[k.slot]
        );

        assert(legal25(l,m,e.target));

        assert(
            e.delta_energy ==
            total_energy(l,e.target)-E
        );

        assert(
            e.delta_K ==
            eligible_count(l,e.target)-K
        );

        auto r = propose(
            l,m,e.target,e.reverse
        );

        assert(r.valid);
        assert(r.key == e.reverse);
        assert(r.reverse == k);

        assert(same_state(r.target,x));

        assert(
            r.proposal_weight ==
            e.proposal_weight
        );

        assert(
            r.delta_energy == -e.delta_energy
        );

        assert(r.delta_K == -e.delta_K);

        const auto cy = counts25(e.target);

        if (k.slot == 6) {

            const int j =
                l.neighbor[k.anchor][k.direction];

            const int b =
                l.edge_at[k.anchor][k.direction];

            const bool born = !x.edge_slots[b];

            if (born)
                ++out.birth;
            else
                ++out.death;

            assert(
                e.target.material == x.material
            );

            for (int h = 0;
                 h < int(l.edges.size()); ++h) {

                if (h != b)
                    assert(
                        e.target.edge_slots[h] ==
                        x.edge_slots[h]
                    );
            }

            assert(
                bool(e.target.edge_slots[b]) ==
                born
            );

            if (born) {
                const auto p =
                    *e.target.edge_slots[b];

                const bool canon =
                    l.edges[b].i == k.anchor;

                assert(
                    (canon ? p.at_i : p.at_j)
                    == k.u/3
                );

                assert(
                    (canon ? p.at_j : p.at_i)
                    == k.u%3
                );
            }

            // Opposite anchor, transposed site pair.
            int swap_u =
                3*(k.u%3) + k.u/3;

            auto other = propose(
                l,m,x,
                {6,j,(k.direction+2)%4,swap_u}
            );

            assert(other.valid);

            assert(
                same_state(other.target,e.target)
            );

            assert(other.proposal_weight == 21);
            assert(other.reverse == other.key);

            assert(e.reverse == k);
            assert(e.delta_energy == 0);
            assert(e.delta_K == 0);

        } else {

            assert(
                e.target.edge_slots ==
                x.edge_slots
            );
        }

        // Audit both baths on the same event support.
        for (auto bath :
             {Bath25::EQ,Bath25::DRIVE}) {

            const int w = k.slot == 4
                ? -20*(cy[0]-cx[0])
                  + (bath == Bath25::DRIVE
                     ? 24 : 6)*(cy[1]-cx[1])
                  + (bath == Bath25::DRIVE
                     ? -12 : 6)*(cy[2]-cx[2])
                : 0;

            assert(work06(x,e,bath) == w);

            assert(
                work06(e.target,r,bath) == -w
            );

            double p =
                probability06(l,x,e,bath);

            double pr =
                probability06(l,e.target,r,bath);

            assert(p > 0 && pr > 0);
            assert(std::isfinite(p));
            assert(std::isfinite(pr));

            double err = std::abs(
                std::log(p) - std::log(pr)
                + (e.delta_energy-w)/20.0
                + e.delta_K*std::log(2.0)
            );

            out.residual =
                std::max(out.residual,err);

            assert(err <= 1e-12);
        }
    });

    assert(qsum <= denominator06(l));

    out.qmax = std::max(out.qmax,qsum);
}int main(int argc,char** argv) {

    const Lattice l(2);

    assert(l.N == 4);
    assert(l.edges.size() == 4);

    const std::array<Model,3> models{
        Model::A,Model::A2,Model::A3
    };

    const std::array<U,3> expected{
        679127,217457,1801825
    };

    for (int t = 0; t < 3; ++t) {

        if (argc > 1 &&
            std::string(argv[1]) !=
            std::to_string(t))
            continue;

        Audit out;

        for (int code = 0;
             code < 14641; ++code) {

            MicroState x;

            x.material.resize(4);
            x.edge_slots.resize(4);

            int v = code;

            for (int& s : x.material) {
                s = v%11;
                v /= 11;
            }

            std::array<int,4> used{};
            std::array<bool,16> seen{};

            auto visit = [&](
                const MicroState& y,
                const std::array<int,4>& u,
                int mask
            ) {
                if (!seen[mask]) {
                    seen[mask] = true;
                    ++out.macro;
                }

                audit_state(
                    l,models[t],y,u,out
                );
            };

            states(
                l,models[t],x,0,used,0,visit
            );
        }

        assert(out.micro == expected[t]);
        assert(out.macro == 43553);

        assert(out.keys == out.micro*276);

        assert(out.birth == out.death);

        assert(
            out.n[6] == out.birth+out.death
        );

        assert(
            out.qmax ==
            (t == 0 ? 6804 :
             t == 1 ? 6396 : 7236)
        );

        std::cout
            << "model=" << t
            << " micro=" << out.micro
            << " macro=" << out.macro
            << " keys=" << out.keys
            << " qmax=" << out.qmax
            << "/" << denominator06(l)
            << "\n";

        for (int a = 0; a <= 6; ++a)
            std::cout
                << "slot " << a
                << " " << out.n[a]
                << "\n";

        std::cout
            << "birth=" << out.birth
            << " death=" << out.death
            << " LDB=" << std::scientific
            << std::setprecision(4)
            << out.residual
            << " PASS\n" << std::flush;
    }
}