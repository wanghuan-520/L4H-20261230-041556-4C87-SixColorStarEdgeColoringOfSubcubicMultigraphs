#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <iostream>
#include <set>
#include <string>
#include <utility>
#include <vector>

using Rule = std::array<int, 4>;
using Types = std::array<int, 6>;
static constexpr std::array<std::pair<int,int>,6> Arms{
    {{0,1},{0,2},{0,3},{1,2},{1,3},{2,3}}
};
static constexpr std::array<const char*,6> Names{"1","11","121","1121","1211","long"};
static constexpr std::array<int,6> Reversed{0,1,2,4,3,5};

static int arm_index(int a, int b) {
    if (a > b) std::swap(a,b);
    return static_cast<int>(std::find(Arms.begin(),Arms.end(),std::pair{a,b})-Arms.begin());
}

static bool canonical(const Types& types) {
    std::array<int,4> permutation{0,1,2,3};
    do {
        Types relabeled{};
        for (int i=0;i<6;++i) {
            const auto [x,y]=Arms[i];
            const auto a=permutation[x], b=permutation[y];
            relabeled[arm_index(a,b)]=(a<b ? types[i] : Reversed[types[i]]);
        }
        if (relabeled<types) return false;
    } while (std::next_permutation(permutation.begin(),permutation.end()));
    return true;
}

struct Template {
    std::vector<std::vector<std::pair<int,int>>> incident =
        std::vector<std::vector<std::pair<int,int>>>(4);
    std::vector<std::vector<int>> domain;
    std::array<std::vector<int>,6> visible;
    std::array<std::vector<int>,6> ports;
    std::vector<std::vector<int>> adjacent;
    std::vector<std::vector<Rule>> rules;

    int vertex() {
        incident.emplace_back();
        return static_cast<int>(incident.size())-1;
    }

    int add_class(int x, int y, int size, int allowed) {
        const int edge=static_cast<int>(domain.size());
        incident[x].emplace_back(y,edge);
        incident[y].emplace_back(x,edge);
        domain.emplace_back();
        for (int palette=1;palette<64;++palette)
            if ((palette&allowed)==palette && std::popcount(unsigned(palette))==size)
                domain.back().push_back(palette);
        return edge;
    }

    explicit Template(const Types& types) {
        for (int i=0;i<6;++i) {
            const auto [a,b]=Arms[i];
            if (types[i]==5) {
                for (const int branch : {a,b}) {
                    const int middle=vertex(), leaf=vertex();
                    visible[i].push_back(add_class(branch,middle,1,7));
                    add_class(middle,leaf,2,24);
                    const int pendant=vertex();
                    ports[i].push_back(add_class(middle,pendant,1,32));
                }
            } else {
                const std::string multiplicities=Names[types[i]];
                int x=a;
                for (std::size_t j=0;j<multiplicities.size();++j) {
                    const int y=(j+1==multiplicities.size() ? b : vertex());
                    visible[i].push_back(add_class(x,y,multiplicities[j]-'0',63));
                    x=y;
                    if (x!=b) {
                        const int pendant=vertex();
                        ports[i].push_back(add_class(x,pendant,1,63));
                    }
                }
            }
        }
        adjacent.resize(domain.size());
        rules.resize(domain.size());
        for (const auto& at : incident)
            for (const auto [v,e] : at)
                for (const auto [w,f] : at)
                    if (e!=f) adjacent[e].push_back(f);
        std::set<Rule> distinct;
        Rule word{};
        for (int start=0;start<static_cast<int>(incident.size());++start)
            enumerate_words(start,start,1ULL<<start,0,word,distinct);
        // Each stored rule lists its two opposite pairs consecutively.
        for (const Rule& rule : distinct)
            for (unsigned i=0;i<4;++i)
                rules[rule[i]].push_back({rule[i],rule[i^1],rule[i^2],rule[i^3]});
    }

    void enumerate_words(int start,int last,std::uint64_t seen,int depth,Rule& word,
                         std::set<Rule>& distinct) const {
        if (depth==4) {
            Rule canonical_word{std::min(word[0],word[2]),std::max(word[0],word[2]),
                                std::min(word[1],word[3]),std::max(word[1],word[3])};
            if (canonical_word[0]>canonical_word[2]) {
                std::swap(canonical_word[0],canonical_word[2]);
                std::swap(canonical_word[1],canonical_word[3]);
            }
            distinct.insert(canonical_word);
            return;
        }
        for (const auto [next,e] : incident[last]) {
            if ((seen & (1ULL<<next)) && !(depth==3 && next==start)) continue;
            word[depth]=e;
            enumerate_words(start,next,seen | (1ULL<<next),depth+1,word,distinct);
        }
    }
};

struct Solver {
    const Template& graph;
    std::vector<int> color;
    std::uint64_t nodes=0;

    explicit Solver(const Template& graph) : graph(graph), color(graph.domain.size(),0) {}

    int forbidden(int edge) const {
        int mask=0;
        for (const int near : graph.adjacent[edge]) mask|=color[near];
        for (const auto& [self, match, a, b] : graph.rules[edge])
            if (color[a]&color[b]) mask|=color[match];
        return mask;
    }

    bool search() {
        ++nodes;
        int chosen=-1;
        std::vector<int> choices;
        std::size_t priority=0;
        for (std::size_t edge=0;edge<color.size();++edge) {
            if (color[edge]) continue;
            std::vector<int> allowed;
            const int mask=forbidden(static_cast<int>(edge));
            for (const int palette : graph.domain[edge])
                if (!(palette&mask)) allowed.push_back(palette);
            if (allowed.empty()) return false;
            const std::size_t rank=graph.adjacent[edge].size()+graph.rules[edge].size();
            if (chosen<0 || allowed.size()<choices.size() ||
                (allowed.size()==choices.size() && rank>priority)) {
                chosen=static_cast<int>(edge);
                choices=std::move(allowed);
                priority=rank;
            }
        }
        if (chosen<0) return true;
        for (const int palette : choices) {
            color[chosen]=palette;
            if (search()) return true;
        }
        color[chosen]=0;
        return false;
    }
};

static void emit_palette(int mask) {
    std::cout << "[";
    bool first=true;
    for (int c=0;c<6;++c) if (mask&(1<<c)) {
        if (!first) std::cout << ",";
        std::cout << c;
        first=false;
    }
    std::cout << "]";
}

int main() {
    std::uint64_t searched_nodes=0, maximum_nodes=0;
    int solved=0;
    std::cout << "[\n";
    for (int raw=0;raw<46656;++raw) {
        Types types{};
        int rest=raw;
        for (int j=5;j>=0;--j) {
            types[j]=rest%6;
            rest/=6;
        }
        if (!canonical(types)) continue;
        const Template graph(types);
        Solver solver(graph);
        if (!solver.search()) {
            std::cerr << "Unsolved:";
            for (const int type : types) std::cerr << ' ' << Names[type];
            std::cerr << "; nodes=" << solver.nodes << "\n";
            return 1;
        }
        searched_nodes+=solver.nodes;
        maximum_nodes=std::max(maximum_nodes,solver.nodes);
        if (solved++) std::cout << ",\n";
        std::cout << "{\"types\":[";
        for (int j=0;j<6;++j) {
            if (j) std::cout << ",";
            std::cout << "\"" << Names[types[j]] << "\"";
        }
        std::cout << "],\"palettes\":[";
        for (int j=0;j<6;++j) {
            if (j) std::cout << ",";
            std::cout << "[";
            bool first=true;
            for (const int e : graph.visible[j]) {
                if (!first) std::cout << ",";
                emit_palette(solver.color[e]);
                first=false;
            }
            std::cout << "]";
        }
        std::cout << "],\"ports\":[";
        for (int j=0;j<6;++j) {
            if (j) std::cout << ",";
            std::cout << "[";
            bool first=true;
            for (const int e : graph.ports[j]) {
                if (!first) std::cout << ",";
                std::cout << std::countr_zero(unsigned(solver.color[e]));
                first=false;
            }
            std::cout << "]";
        }
        std::cout << "]}";
    }
    std::cout << "\n]\n";
    std::cerr << solved << " canonical templates solved; " << searched_nodes
              << " search nodes, maximum " << maximum_nodes << " per template.\n";
}
