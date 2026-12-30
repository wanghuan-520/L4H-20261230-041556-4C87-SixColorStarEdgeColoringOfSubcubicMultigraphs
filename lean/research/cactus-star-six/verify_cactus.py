from collections import Counter
from time import monotonic

from verify_pseudoforest import graph, verify, weighted
from verify_two_cactus import color_tree, pair_palette, rim_colors


def color_cactus(n, edges, cycles):
    adj = graph(n, edges)
    colors = [None] * len(edges)
    pairs = [list(zip(cycle, cycle[1:] + cycle[:1])) for cycle in cycles]
    blocked = {frozenset(pair) for rim in pairs for pair in rim}
    on_rim = {u: i for i, cycle in enumerate(cycles) for u in cycle}
    trees = {}
    remaining = set(range(n))
    while remaining:
        root = remaining.pop()
        stack = [root]
        vertices = [root]
        while stack:
            v = stack.pop()
            for u in adj[v]:
                if u in remaining and frozenset((u, v)) not in blocked:
                    remaining.remove(u)
                    vertices.append(u)
                    stack.append(u)
        incidences = [u for u in vertices if u in on_rim]
        for u in incidences:
            trees[u] = incidences

    def other_tree_vertex(v):
        (u,) = (u for u in adj[v] if frozenset((u, v)) not in blocked)
        return u

    def root_colors(v):
        return {colors[e] for u, es in adj[v].items() if frozenset((u, v)) in blocked
                for e in es}

    seen = set()

    def paint_rim(i, parent, reserved, forbidden):
        seen.add(i)
        cycle = cycles[i]
        palette = rim_colors([len(adj[u][v]) for u, v in pairs[i]])
        mapping = {}
        available = set(range(6)) - {reserved}
        if parent is not None:
            root_palette = {c for (u, v), group in zip(pairs[i], palette)
                            if parent == u or parent == v for c in group}
            choices = sorted(available - forbidden)[:2]
            assert len(root_palette) == len(choices) == 2
            mapping.update(zip(sorted(root_palette), choices))
            available.difference_update(choices)
        mapping.update(zip([c for c in range(5) if c not in mapping], sorted(available)))
        for (u, v), group in zip(pairs[i], palette):
            for e, c in zip(adj[u][v], group):
                colors[e] = mapping[c]
        for root in cycle:
            if root == parent or not any(frozenset((u, root)) not in blocked for u in adj[root]):
                continue
            color_tree(adj, colors, root, blocked, pair_palette(reserved, root_colors(root)))
            for leaf in trees[root]:
                if leaf == root:
                    continue
                incoming = other_tree_vertex(leaf)
                (e,) = adj[leaf][incoming]
                next_reserved = colors[e]
                if incoming == root:
                    next_forbidden = root_colors(root)
                else:
                    next_forbidden = {
                        colors[f] for w, fs in adj[incoming].items()
                        if w != leaf and frozenset((incoming, w)) not in blocked for f in fs
                    }
                assert on_rim[leaf] not in seen
                paint_rim(on_rim[leaf], leaf, next_reserved, next_forbidden)

    paint_rim(0, None, 5, set())
    assert len(seen) == len(cycles) and all(c is not None for c in colors)
    return colors


def rim_edges(cycle):
    return tuple(tuple(sorted((u, v))) for u, v in zip(cycle, cycle[1:] + cycle[:1]))


def verify_general(bound):
    levels = [set() for _ in range(bound+1)]
    for a in range(3, bound-5):
        cycle = tuple(range(a))
        levels[a].add((rim_edges(cycle), (cycle,)))
    total = Counter()
    for n in range(3, bound+1):
        counts = Counter()
        for skeleton, cycles in levels[n]:
            degree = [0] * n
            for u, v in skeleton:
                degree[u] += 1
                degree[v] += 1
            if len(cycles) >= 3:
                for edges in weighted(n, skeleton, degree):
                    counts["multigraphs"] += 1
                    counts[f"rings_{len(cycles)}"] += 1
                    counts.update(verify(n, edges, color_cactus(n, edges, cycles)))
            for u in range(n):
                if degree[u] >= 3:
                    continue
                if n < bound and len(cycles) + (bound-n-1)//3 >= 3:
                    levels[n+1].add((skeleton + ((u, n),), cycles))
                for length in range(3, bound-n+1):
                    if len(cycles) + 1 + (bound-n-length)//3 < 3:
                        continue
                    child = tuple(range(n, n+length))
                    levels[n+length].add((skeleton + ((u, n),) + rim_edges(child),
                                          cycles + (child,)))
        total.update(counts)
        print(n, dict(counts), flush=True)
    print("general cactus generated representatives", dict(total), "through", bound)


if __name__ == "__main__":
    start = monotonic()
    try:
        verify_general(12)
        print("all checks completed")
    finally:
        print(f"elapsed {monotonic()-start:.3f}s")
