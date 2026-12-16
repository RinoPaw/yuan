#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>

namespace fs = std::filesystem;
using Tick = std::uint64_t;
constexpr int side = 32;
constexpr int sites = side * side;
constexpr int score_start = 512 * sites;
constexpr int score_end = 768 * sites;
constexpr int age_width = 64 * sites;
constexpr std::array<Tick, 4> checkpoint_ticks{0, 128 * sites, score_start, score_end};
constexpr int first_seed = 160;
constexpr int worlds = 8;
constexpr int variants = 3;
constexpr int block = 64;
constexpr Tick no_death = std::numeric_limits<Tick>::max();

void require(bool condition, const char* message) {
    if (!condition) throw std::runtime_error(message);
}

template<class Record>
std::vector<Record> read_records(const fs::path& path) {
    const auto bytes = fs::file_size(path);
    require(bytes % sizeof(Record) == 0, "partial binary record");
    std::vector<Record> records(bytes / sizeof(Record));
    std::ifstream input(path, std::ios::binary);
    input.read(reinterpret_cast<char*>(records.data()), static_cast<std::streamsize>(bytes));
    require(input.good(), "failed to read archive record");
    return records;
}

unsigned eval(unsigned rule, unsigned i) { return (rule >> (3 * i)) & 7; }

unsigned compose(unsigned outer, unsigned inner) {
    unsigned result = 0;
    for (unsigned i = 0; i < 8; ++i) result |= eval(outer, eval(inner, i)) << (3 * i);
    return result;
}

int neighbor(int site, int direction) {
    constexpr std::array<int, 4> dy{1, -1, 0, 0}, dx{0, 0, 1, -1};
    return (site / side + dy[direction] + side) % side * side +
           (site % side + dx[direction] + side) % side;
}

struct Options {
    std::array<int, 8> id{};
    int count = 0;

    void add(int parent) {
        require(count < static_cast<int>(id.size()), "too many source/branch options");
        id[count++] = parent;
    }

    bool multiple_sources() const {
        return count > 1 && std::any_of(id.begin() + 1, id.begin() + count,
                                      [&](int other) { return other != id[0]; });
    }
};

struct Actor {
    Tick birth = 0;
    Tick death = no_death;
    unsigned material = 0;
    unsigned rule = 0;
    unsigned role = 0;
    int observed = 0;
    std::array<Options, variants> choices;
};

struct History {
    std::vector<Actor> actors{Actor{}};
    std::vector<int> scored;
    unsigned births = 0;
    unsigned deaths = 0;
    unsigned records = 0;
};

void audit_checkpoint(const fs::path& root, int seed, Tick tick,
                      const std::array<int, sites>& present, const History& history) {
    const auto path = root / ("history_32_16_" + std::to_string(seed) + "_2_4_" +
                             (tick == score_end ? "1_" : "0_") + std::to_string(tick) + ".bin");
    const auto rows = read_records<std::array<std::uint32_t, 11>>(path);
    require(rows.size() == sites, "wrong checkpoint size");
    for (int site = 0; site < sites; ++site) {
        if (present[site] == 0) {
            require(rows[site][0] == 0xffffffffu && rows[site][10] == 0xffffffffu,
                    "checkpoint vacancy disagrees with replay");
        } else {
            const auto& actor = history.actors[present[site]];
            require(rows[site][0] == actor.material && rows[site][10] == actor.rule,
                    "checkpoint role/rule disagrees with replay");
        }
    }
}

History replay(const fs::path& root, int seed) {
    using Record = std::array<Tick, 8>;
    const auto logs = read_records<Record>(root / ("log_2_" + std::to_string(seed) + ".bin"));
    History history;
    history.records = static_cast<unsigned>(logs.size());
    std::array<int, sites> present{};
    std::size_t checkpoint = 0;
    Tick prior_tick = 0;
    for (const auto& [tick, kind, raw_id, raw_site, source, partner, material, rule] : logs) {
        require(tick >= prior_tick && tick < score_end && raw_site < sites && material < 16 && rule < (1u << 24),
                "out-of-range lineage event");
        prior_tick = tick;
        const auto id = static_cast<int>(raw_id);
        const auto site = static_cast<int>(raw_site);
        while (kind != 0 && checkpoint < checkpoint_ticks.size() && checkpoint_ticks[checkpoint] <= tick) {
            audit_checkpoint(root, seed, checkpoint_ticks[checkpoint++], present, history);
        }
        if (kind == 2) {
            require(id > 0 && present[site] == id, "death has no matching live actor");
            auto& actor = history.actors[id];
            require(actor.material == material && actor.rule == rule && actor.death == no_death,
                    "death mismatch");
            actor.death = tick;
            present[site] = 0;
            ++history.deaths;
            continue;
        }

        require(raw_id == history.actors.size() && present[site] == 0, "nonmonotone id or occupied birth site");
        Actor actor;
        actor.birth = tick;
        actor.material = static_cast<unsigned>(material);
        actor.rule = static_cast<unsigned>(rule);
        const unsigned left = 4 * (eval(actor.rule, 1) & 3) + (eval(actor.rule, 2) & 3);
        const unsigned right = 4 * (eval(actor.rule, 3) & 3) + (eval(actor.rule, 4) & 3);
        actor.role = 1024 * actor.material + 256 * (eval(actor.rule, 0) & 3) +
                     16 * std::min(left, right) + std::max(left, right);
        if (kind == 0) {
            require(tick == 0 && checkpoint == 0 && source == 0 && partner == 0, "invalid initial actor");
        } else {
            require(kind == 1 && source > 0 && source < raw_id && partner < raw_id, "invalid parent identity");
            bool observed_possible = false;
            const Tick observed_age = (tick - history.actors[source].birth) / age_width;
            for (int direction = 0; direction < 4; ++direction) {
                const int source_site = neighbor(site, direction);
                const int parent_id = present[source_site];
                const int partner_id = present[neighbor(source_site, direction)];
                if (!parent_id) continue;
                const auto& parent = history.actors[parent_id];
                for (unsigned branch = 0; branch < 2; ++branch) {
                    const unsigned i = branch ? 1 : 3;
                    if (4 * (eval(parent.rule, i) & 3) + (eval(parent.rule, i + 1) & 3) != material) continue;
                    const unsigned other = history.actors[partner_id].rule;
                    const unsigned composed = !partner_id ? parent.rule :
                        (branch ? compose(parent.rule, other) : compose(other, parent.rule));
                    if (composed != rule) continue;
                    observed_possible |= static_cast<Tick>(parent_id) == source && static_cast<Tick>(partner_id) == partner;
                    actor.choices[0].add(parent_id);
                    if ((partner_id != 0) != (partner != 0)) continue;
                    actor.choices[1].add(parent_id);
                    if ((tick - parent.birth) / age_width == observed_age) actor.choices[2].add(parent_id);
                }
            }
            require(observed_possible, "observed catalyst or composition partner absent from exact reconstruction");
            require(actor.choices[0].count && actor.choices[1].count && actor.choices[2].count, "empty choice set");
            actor.observed = static_cast<int>(source);
            ++history.births;
            if (tick >= score_start) history.scored.push_back(id);
        }
        history.actors.push_back(actor);
        present[site] = id;
    }
    while (checkpoint < checkpoint_ticks.size()) {
        audit_checkpoint(root, seed, checkpoint_ticks[checkpoint++], present, history);
    }
    return history;
}

template<class Counts, class Weight>
void check_three(const Actor& youngest, const Actor& parent, const Actor& oldest, Weight weight, Counts& counts) {
    if (oldest.death >= youngest.birth || youngest.role == parent.role || youngest.role != oldest.role) return;
    counts[0] += weight;
    if (youngest.rule == oldest.rule) counts[2] += weight;
}

template<class Counts, class Weight>
void check_four(const Actor& youngest, const Actor& parent, const Actor& grandparent, const Actor& oldest,
                Weight weight, Counts& counts) {
    if (oldest.death < youngest.birth && youngest.role != parent.role &&
        youngest.role == grandparent.role && parent.role == oldest.role) counts[1] += weight;
}

std::array<int, 3> score(const History& history, const std::vector<int>& parents) {
    std::array<int, 3> counts{};
    const auto& actors = history.actors;
    for (int child : history.scored) {
        const int parent = parents[child];
        const int grandparent = parents[parent];
        if (!grandparent) continue;
        const auto& youngest = actors[child];
        if (youngest.role != actors[grandparent].role || youngest.role == actors[parent].role) continue;
        check_three(youngest, actors[parent], actors[grandparent], 1, counts);
        if (int oldest = parents[grandparent]) {
            check_four(youngest, actors[parent], actors[grandparent], actors[oldest], 1, counts);
        }
    }
    return counts;
}

std::array<double, 3> expectation(const History& history, int variant) {
    std::array<double, 3> counts{};
    const auto& actors = history.actors;
    for (int child : history.scored) {
        const auto& youngest = actors[child];
        const Options& first = youngest.choices[variant];
        for (int i = 0; i < first.count; ++i) {
            const auto& parent = actors[first.id[i]];
            if (youngest.role == parent.role) continue;
            const Options& second = parent.choices[variant];
            for (int j = 0; j < second.count; ++j) {
                const auto& grandparent = actors[second.id[j]];
                if (youngest.role != grandparent.role) continue;
                const double weight = 1.0 / (first.count * second.count);
                check_three(youngest, parent, grandparent, weight, counts);
                const Options& third = grandparent.choices[variant];
                for (int k = 0; k < third.count; ++k) {
                    check_four(youngest, parent, grandparent, actors[third.id[k]], weight / third.count, counts);
                }
            }
        }
    }
    return counts;
}

struct Random {
    Tick state;

    Tick next() {
        Tick result = (state += 0x9e3779b97f4a7c15ULL);
        result = (result ^ (result >> 30)) * 0xbf58476d1ce4e5b9ULL;
        result = (result ^ (result >> 27)) * 0x94d049bb133111ebULL;
        return result ^ (result >> 31);
    }

    unsigned choose(unsigned n) {
        const Tick threshold = (Tick{0} - n) % n;
        Tick value;
        do { value = next(); } while (value < threshold);
        return static_cast<unsigned>(value % n);
    }
};

int main(int argc, char** argv) try {
    require(argc == 5, "use INPUT OUTPUT THREADS DRAWS (absolute input/output paths)");
    const fs::path root(argv[1]), output(argv[2]);
    require(root.is_absolute() && output.is_absolute() && fs::is_directory(output), "invalid path");
    const int workers = std::stoi(argv[3]);
    const int draws = std::stoi(argv[4]);
    require(workers > 0 && workers <= 64 && draws >= block && draws % block == 0, "invalid thread/draw count");
    require(!fs::exists(output / "worlds.csv") && !fs::exists(output / "draws.csv"), "refuse to overwrite outputs");
    std::array<History, worlds> history;
    std::ofstream headline(output / "worlds.csv");
    headline << "seed,variant,records,all_births,all_deaths,scored,variable,observed_aba,observed_abab,observed_exact,expected_aba,expected_abab,expected_exact\n";
    headline << std::setprecision(17);
    for (int world = 0; world < worlds; ++world) {
        const int seed = first_seed + world;
        history[world] = replay(root, seed);
        const auto& h = history[world];
        std::vector<int> parents;
        for (const auto& actor : h.actors) parents.push_back(actor.observed);
        const auto observed = score(h, parents);
        for (int variant = 0; variant < variants; ++variant) {
            const auto expected = expectation(h, variant);
            int variable = 0;
            for (int child : h.scored) variable += h.actors[child].choices[variant].multiple_sources();
            headline << seed << ',' << variant << ',' << h.records << ',' << h.births << ',' << h.deaths << ','
                     << h.scored.size() << ',' << variable;
            for (const auto value : observed) headline << ',' << value;
            for (const auto value : expected) headline << ',' << value;
            headline << '\n';
        }
    }
    headline.close();
    require(headline.good(), "could not write world records");
    std::cout << "Replayed " << worlds << " histories and " << worlds * checkpoint_ticks.size()
              << " checkpoints; starting " << workers << " CPU threads" << std::endl;

    const auto start = std::chrono::steady_clock::now();
    const int blocks_per_case = draws / block;
    const int jobs = worlds * variants * blocks_per_case;
    std::vector<std::array<int, 3>> values(worlds * variants * draws);
    std::atomic<int> next{0};
    std::atomic<int> finished{0};
    std::vector<std::thread> threads;
    for (int worker = 0; worker < workers; ++worker) {
        threads.emplace_back([&] {
            std::vector<int> parents;
            for (int job = next.fetch_add(1); job < jobs; job = next.fetch_add(1)) {
                const int group = job / blocks_per_case;
                const int first = (job % blocks_per_case) * block;
                const int variant = group % variants;
                const auto& h = history[group / variants];
                parents.resize(h.actors.size());
                for (int draw = first; draw < first + block; ++draw) {
                    const auto index = group * draws + draw;
                    Random key{20261212ULL + static_cast<Tick>(index)};
                    Random rng{key.next()};
                    for (std::size_t id = 1; id < parents.size(); ++id) {
                        const auto& options = h.actors[id].choices[variant];
                        parents[id] = options.count > 1 ? options.id[rng.choose(options.count)] : options.id[0];
                    }
                    values[index] = score(h, parents);
                }
                const int done = ++finished;
                if (done % 2048 == 0) std::cout << done << '/' << jobs << " blocks\n" << std::flush;
            }
        });
    }
    for (auto& thread : threads) thread.join();
    const auto seconds = std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count();
    std::ofstream out(output / "draws.csv");
    out << "seed,variant,draw,aba,abab,exact_aba\n";
    for (int group = 0; group < worlds * variants; ++group) {
        for (int draw = 0; draw < draws; ++draw) {
            out << first_seed + group / variants << ',' << group % variants << ',' << draw;
            for (const auto value : values[group * draws + draw]) out << ',' << value;
            out << '\n';
        }
    }
    out.close();
    require(out.good(), "could not write replicate records");
    std::cout << "Completed " << values.size() << " draws in " << seconds << " s" << std::endl;
    return 0;
} catch (const std::exception& error) {
    std::cerr << error.what() << '\n';
    return 1;
}
