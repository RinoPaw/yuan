#include "events25.hpp"
#include <iostream>

using namespace lhidden;

MicroState blank(const Lattice& l) {
    MicroState x;
    x.material.resize(l.N, 0);
    x.edge_slots.resize(l.edges.size());
    return x;
}

void bind(
    const Lattice& l,
    MicroState& x,
    int i, int j,
    int a, int b
) {
    for (std::size_t n = 0;
         n < l.edges.size(); ++n) {

        const auto& edge = l.edges[n];

        if (edge.i == i && edge.j == j) {
            x.edge_slots[n] = SitePair{a,b};
            return;
        }

        if (edge.i == j && edge.j == i) {
            x.edge_slots[n] = SitePair{b,a};
            return;
        }
    }

    assert(false);
}

Event check(
    const Lattice& l,
    Model m,
    const MicroState& x,
    EventKey k,
    int q
) {
    auto e = propose_slot25(l,m,x,k);

    assert(e.valid);
    assert(e.key == k);
    assert(e.proposal_weight == q);

    assert_reverse25(l,m,x,e);

    return e;
}

void reject(
    const Lattice& l,
    Model m,
    const MicroState& x,
    EventKey k
) {
    assert(!propose_slot25(l,m,x,k).valid);
}

int main() {
    const Lattice l(3);

    const std::array<Model,3> models{
        Model::A, Model::A2, Model::A3
    };

    // Slot 0 resource movement regression.
    for (int s : {9,10}) {
        auto x = blank(l);
        x.material[4] = s;

        auto e = propose_slot05(
            l, Model::A, x, {0,4,0}
        );

        assert(e.valid);
        assert(e.target.material[4] == 0);
        assert(e.target.material[5] == s);

        auto r = propose_slot05(
            l, Model::A, e.target, e.reverse
        );

        assert(r.valid);
        assert(same_state(r.target,x));
        assert(e.delta_energy == -r.delta_energy);
        assert(e.delta_K == -r.delta_K);
    }

    // Slots 2,3: degree 2, site 2 free.
    auto x = blank(l);

    x.material[4] = 6;
    x.material[5] = 2;
    x.material[7] = 1;
    x.material[1] = 10;

    bind(l,x,4,5,0,0);
    bind(l,x,4,7,1,0);

    assert(legal25(l,Model::A,x));

    for (auto m : models) {
        auto e = check(l,m,x,{2,4,0},756);
        assert(e.target.material[4] == 2);

        auto f = check(l,m,x,{3,4,1},189);
        assert(f.target.material[4] == 2);
        assert(f.target.material[1] == 9);
    }

    // Same macrostate, but site 2 occupied.
    bind(l,x,4,7,2,0);

    assert(legal25(l,Model::A,x));

    reject(l,Model::A,x,{2,4,0});
    reject(l,Model::A,x,{3,4,1});

    check(l,Model::A3,x,{2,4,0},756);
    check(l,Model::A3,x,{3,4,1},189);

    assert(!legal25(l,Model::A2,x));

    // Degree 1, site 2 still occupied.
    auto one = x;
    one.edge_slots[l.edge_at[4][0]].reset();

    assert(legal25(l,Model::A,one));

    reject(l,Model::A,one,{2,4,0});
    reject(l,Model::A,one,{3,4,1});

    check(l,Model::A3,one,{2,4,0},756);
    check(l,Model::A3,one,{3,4,1},189);

    // Degree 3 with physically realizable W neighbor.
    x.material[3] = 2;
    bind(l,x,4,3,1,0);

    assert(legal25(l,Model::A,x));

    reject(l,Model::A,x,{2,4,0});
    reject(l,Model::A,x,{3,4,1});

    assert(!legal25(l,Model::A2,x));

    check(l,Model::A3,x,{2,4,0},756);
    check(l,Model::A3,x,{3,4,1},189);    for (auto m : models) {

        // Slots 2,3: all material orientations
        // and all resource directions.
        for (int p = 1; p <= 4; ++p) {
            auto t = blank(l);
            t.material[4] = p;

            auto e = check(
                l,m,t,{2,4,0},756
            );

            assert(e.target.material[4] == p+4);
            assert(e.delta_energy == 12);
            assert(e.delta_K == 0);

            reject(l,m,t,{2,4,1});

            for (int d = 0; d < 4; ++d) {
                t = blank(l);
                t.material[4] = p;

                const int j = l.neighbor[4][d];

                t.material[j] = 9;

                e = check(l,m,t,{3,4,d},189);

                assert(e.target.material[4] == p+4);
                assert(e.target.material[j] == 10);
                assert(e.delta_energy == 8);
                assert(e.delta_K == 0);

                assert(work25(
                    t,e,Bath25::DRIVE
                ) == 0);
            }
        }

        // Slot 4: all six insertion variants,
        // all boundary sites and inverse removal.
        for (int i = 0; i < l.N; ++i) {
            for (int o = 0; o < 6; ++o) {
                auto t = blank(l);

                if (i == 4) {
                    reject(l,m,t,{4,i,o});
                    continue;
                }

                auto e = check(
                    l,m,t,{4,i,o},108
                );

                assert(e.reverse.direction == 6);

                assert(
                    e.target.material[i] ==
                    (o < 4 ? o+1 :
                     o == 4 ? 9 : 10)
                );

                assert(
                    work25(t,e,Bath25::EQ) ==
                    (o < 4 ? -20 : 6)
                );

                assert(
                    work25(t,e,Bath25::DRIVE) ==
                    (o < 4 ? -20 :
                     o == 4 ? 24 : -12)
                );

                reject(l,m,e.target,{4,i,o});
            }
        }

        auto t = blank(l);

        // Empty removal.
        reject(l,m,t,{4,0,6});

        // A cannot leave directly.
        t.material[0] = 5;
        reject(l,m,t,{4,0,6});

        // Bound P cannot leave.
        t = blank(l);
        t.material[0] = 2;
        t.material[1] = 2;

        bind(l,t,0,1,0,0);

        assert(legal25(l,m,t));
        reject(l,m,t,{4,0,6});

        // Slot 5: 12 ordered direction pairs
        // times 4 material orientations.
        for (int p = 1; p <= 4; ++p) {
            for (int df = 0; df < 4; ++df) {
                for (int dv = 0; dv < 4; ++dv) {

                    t = blank(l);
                    t.material[4] = p;

                    const int j = l.neighbor[4][df];
                    const int k = l.neighbor[4][dv];

                    t.material[j] = 9;

                    const EventKey key{
                        5,4,4*df+dv
                    };

                    if (df == dv) {
                        reject(l,m,t,key);
                        continue;
                    }

                    const auto e =
                        check(l,m,t,key,63);

                    assert(e.target.material[4] == 10);
                    assert(e.target.material[j] == 0);
                    assert(e.target.material[k] == p+4);
                    assert(e.reverse == key);

                    assert(work25(
                        t,e,Bath25::DRIVE
                    ) == 0);
                }
            }
        }

        // Slot 5 forward: bound material source.
        t = blank(l);
        t.material[4] = 1;
        t.material[5] = 9;
        t.material[7] = 1;

        bind(l,t,4,7,0,0);

        assert(legal25(l,m,t));
        reject(l,m,t,{5,4,1});

        // Slot 5 reverse: bound A material source.
        t = blank(l);
        t.material[4] = 10;
        t.material[1] = 5;
        t.material[0] = 2;

        bind(l,t,1,0,0,0);

        assert(legal25(l,m,t));
        reject(l,m,t,{5,4,1});
    }

    std::cout
        << "slots 0(F/W),2,3,4,5 fixtures: PASS\n";    const Lattice l2(2);

    std::array<long long,6> n{};

    const int options[6] = {
        0,0,1,4,7,16
    };

    for (auto m : models) {
        for (int code = 0; code < 14641; ++code) {

            auto t = blank(l2);
            int v = code;

            for (int& s : t.material) {
                s = v % 11;
                v /= 11;
            }

            for (int a = 2; a <= 5; ++a) {
                for (int i = 0; i < 4; ++i) {
                    for (int o = 0;
                         o < options[a]; ++o) {

                        auto e = propose_slot25(
                            l2,m,t,{a,i,o}
                        );

                        if (!e.valid)
                            continue;

                        ++n[a];

                        assert_reverse25(
                            l2,m,t,e
                        );
                    }
                }
            }
        }
    }

    assert((
        n == std::array<long long,6>{
            0,0,
            127776,
            23232,
            191664,
            2112
        }
    ));

    for (int a = 2; a <= 5; ++a) {
        std::cout
            << "slot " << a
            << ": " << n[a]
            << " legal proposals\n";
    }

    std::cout
        << "L2 unbound deterministic sweep: PASS\n";
}