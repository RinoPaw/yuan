#define main sampled_observer_main
#include "yuan_lineage_observer.cpp"
#undef main

#include <numeric>

struct Term {
    int child;
    int parent;
    int child_index;
    unsigned allowed_parents;

    bool holds(const std::vector<int>& assignment) const {
        return (child == 0 || assignment[child] == child_index) &&
               (parent == 0 || (allowed_parents & (1u << assignment[parent])) != 0);
    }
};

struct Component {
    std::vector<int> variables;
    std::vector<Term> terms;
};

class Components {
    std::vector<int> roots;

public:
    explicit Components(std::size_t count) : roots(count) {
        std::iota(roots.begin(), roots.end(), 0);
    }

    int root(int id) {
        while (roots[id] != id) {
            roots[id] = roots[roots[id]];
            id = roots[id];
        }
        return id;
    }

    void connect(int left, int right) {
        roots[root(left)] = root(right);
    }
};

struct Bounds {
    int minimum = 0;
    int maximum = 0;
    int fixed_endings = 0;
    int variable_endings = 0;
    int component_count = 0;
    std::size_t largest_component = 0;
    std::uint64_t configurations = 0;
};

bool motif(const Actor& child, const Actor& parent, const Actor& grandparent) {
    return child.role != parent.role && child.role == grandparent.role && grandparent.death < child.birth;
}

Bounds exact_bounds(const History& history, int variant) {
    const auto& actors = history.actors;
    std::vector<std::vector<int>> domain(actors.size());
    std::vector<int> observed;
    for (std::size_t id = 0; id < actors.size(); ++id) {
        const auto& options = actors[id].choices[variant];
        auto& values = domain[id];
        values.assign(options.id.begin(), options.id.begin() + options.count);
        if (values.empty()) values.push_back(0);
        std::sort(values.begin(), values.end());
        values.erase(std::unique(values.begin(), values.end()), values.end());
        observed.push_back(actors[id].observed);
    }

    Components connections(actors.size());
    std::vector<Term> terms;
    int constant = 0;
    Bounds result;
    for (int child : history.scored) {
        bool possible = false;
        bool necessary = true;
        const auto& parent_ids = domain[child];
        for (int parent_index = 0; parent_index < static_cast<int>(parent_ids.size()); ++parent_index) {
            const int parent = parent_ids[parent_index];
            const auto& grandparent_ids = domain[parent];
            unsigned good = 0;
            for (std::size_t i = 0; i < grandparent_ids.size(); ++i) {
                const int grandparent = grandparent_ids[i];
                if (grandparent && motif(actors[child], actors[parent], actors[grandparent])) good |= 1u << i;
            }
            const bool all_good = good == (1u << grandparent_ids.size()) - 1;
            necessary &= all_good;
            if (!good) continue;
            possible = true;
            const int child_variable = parent_ids.size() > 1 ? child : 0;
            const int parent_variable = all_good ? 0 : parent;
            if (!child_variable && !parent_variable) {
                ++constant;
                continue;
            }
            if (child_variable && parent_variable) connections.connect(child_variable, parent_variable);
            terms.push_back({child_variable, parent_variable, parent_index, good});
        }
        result.fixed_endings += necessary;
        result.variable_endings += possible && !necessary;
    }

    std::vector<Component> components(actors.size());
    std::vector<bool> involved(actors.size());
    for (const auto& term : terms) {
        involved[term.child] = involved[term.parent] = true;
        components[connections.root(term.child ? term.child : term.parent)].terms.push_back(term);
    }
    for (int id = 1; id < static_cast<int>(actors.size()); ++id) {
        if (involved[id]) components[connections.root(id)].variables.push_back(id);
    }

    std::vector<int> assignment(actors.size());
    auto low_witness = observed;
    auto high_witness = observed;
    result.minimum = result.maximum = constant;
    for (const auto& component : components) {
        if (component.terms.empty()) continue;
        ++result.component_count;
        result.largest_component = std::max(result.largest_component, component.variables.size());
        std::uint64_t spaces = 1;
        for (int id : component.variables) {
            spaces *= domain[id].size();
            require(spaces <= 16'777'216, "connected component exceeds exact evaluation cap");
        }
        int low = static_cast<int>(component.terms.size()) + 1;
        int high = -1;
        const auto enumerate = [&](const auto& self, std::size_t position) -> void {
            if (position < component.variables.size()) {
                const int id = component.variables[position];
                for (int i = 0; i < static_cast<int>(domain[id].size()); ++i) {
                    assignment[id] = i;
                    self(self, position + 1);
                }
                return;
            }
            int subtotal = 0;
            for (const auto& term : component.terms) subtotal += term.holds(assignment);
            if (subtotal < low) {
                low = subtotal;
                for (int id : component.variables) low_witness[id] = domain[id][assignment[id]];
            }
            if (subtotal > high) {
                high = subtotal;
                for (int id : component.variables) high_witness[id] = domain[id][assignment[id]];
            }
        };
        enumerate(enumerate, 0);
        result.minimum += low;
        result.maximum += high;
        result.configurations += spaces;
    }
    require(score(history, low_witness)[0] == result.minimum && score(history, high_witness)[0] == result.maximum,
            "exact extremum witness failed independent trajectory score");

    int observed_rebuilt = constant;
    for (std::size_t id = 0; id < actors.size(); ++id) {
        const auto& values = domain[id];
        const auto pos = std::find(values.begin(), values.end(), observed[id]);
        require(pos != values.end(), "observed source excluded by configured variant");
        assignment[id] = static_cast<int>(pos - values.begin());
    }
    for (const auto& term : terms) observed_rebuilt += term.holds(assignment);
    require(observed_rebuilt == score(history, observed)[0], "factorized observed score failed replay");
    require(result.fixed_endings <= result.minimum && result.minimum <= observed_rebuilt &&
            observed_rebuilt <= result.maximum && result.maximum <= result.fixed_endings + result.variable_endings,
            "impossible bounds");
    return result;
}

int main(int argc, char** argv) try {
    require(argc == 3, "use INPUT OUTPUT_CSV (absolute paths)");
    const fs::path root(argv[1]), output(argv[2]);
    require(root.is_absolute() && output.is_absolute() && !fs::exists(output), "invalid path or output exists");
    std::array<History, worlds> histories;
    for (int i = 0; i < worlds; ++i) histories[i] = replay(root, first_seed + i);
    std::array<Bounds, worlds * variants> results{};
    std::array<std::exception_ptr, worlds * variants> errors{};
    std::vector<std::thread> threads;
    for (int i = 0; i < static_cast<int>(results.size()); ++i) {
        threads.emplace_back([&, i] {
            try {
                results[i] = exact_bounds(histories[i / variants], i % variants);
            } catch (...) {
                errors[i] = std::current_exception();
            }
        });
    }
    for (auto& worker : threads) worker.join();
    for (const auto& error : errors) if (error) std::rethrow_exception(error);
    std::ofstream file(output);
    file << "seed,variant,min_aba,max_aba,fixed_endings,variable_endings,components,largest_component,configurations\n";
    for (int i = 0; i < static_cast<int>(results.size()); ++i) {
        const auto& r = results[i];
        file << first_seed + i / variants << ',' << i % variants << ',' << r.minimum << ',' << r.maximum
             << ',' << r.fixed_endings << ',' << r.variable_endings << ',' << r.component_count << ','
             << r.largest_component << ',' << r.configurations << '\n';
    }
    file.close();
    require(file.good(), "cannot write bounds file");
    return 0;
} catch (const std::exception& error) {
    std::cerr << error.what() << '\n';
    return 1;
}
