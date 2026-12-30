from collections import Counter
from itertools import product
from time import monotonic
import sys

from verify_pseudoforest import graph, verify, weighted


def rim_colors(multiplicities):
    n = len(multiplicities)
    if 2 not in multiplicities:
        return [(i % 3,) if i < n-1 else (3,) for i in range(n)]
    seam = multiplicities.index(2)
    positions = list(range(seam, n)) + list(range(seam))
    singles = [i for i in positions if multiplicities[i] == 1]
    result = [(0, 1) if m == 2 else () for m in multiplicities]
    for j, i in enumerate(singles):
        result[i] = (2 + j % 3,)
    if result[singles[-1]] == result[singles[0]]:
        result[singles[-1]] = (3,)
    return result


def rim_masks(n):
    def grow(bits):
        if len(bits) == n:
            if bits[0] + bits[-1] <= 3:
                yield bits
            return
        yield from grow(bits + [1])
        if not bits or bits[-1] == 1:
            yield from grow(bits + [2])
    return grow([])


def verify_rims(bound):
    patterns = 0
    words = 0
    for n in range(3, bound+1):
        for multiplicities in rim_masks(n):
            patterns += 1
            palette = rim_colors(multiplicities)
            for k in range(n):
                assert len(palette[k]) == len(set(palette[k])) == multiplicities[k]
                assert not set(palette[k]).intersection(palette[(k+1) % n])
                if n >= 4:
                    for a, b, c, d in product(*(palette[(k+i) % n] for i in range(4))):
                        words += 1
                        assert a != c or b != d
    print("rim patterns", patterns, "four-edge words", words, "through length", bound)


def pair_palette(first_color, forbidden):
    second = tuple(c for c in range(6) if c != first_color and c not in forbidden)[:2]
    first = (first_color, next(c for c in range(6) if c != first_color and c not in second))
    third = tuple(c for c in range(6) if c not in first + second)
    return first, second, third


def color_tree(adj, colors, root, blocked, palette):
    stack = [(root, None, 0)]
    while stack:
        v, parent, depth = stack.pop()
        children = [(w, es) for w, es in adj[v].items()
                    if w != parent and frozenset((v, w)) not in blocked]
        out = [e for _, es in children for e in es]
        assert len(out) <= 2
        for e, color in zip(out, palette[depth % 3]):
            assert colors[e] is None
            colors[e] = color
        stack.extend((w, v, depth+1) for w, _ in children)


def color_two_cactus(n, edges, cycles, distance):
    adj = graph(n, edges)
    colors = [None] * len(edges)
    cycle_pairs = [list(zip(cycle, cycle[1:] + cycle[:1])) for cycle in cycles]
    blocked = {frozenset(pair) for pairs in cycle_pairs for pair in pairs}
    roots = [cycle[0] for cycle in cycles]
    color_tree(adj, colors, roots[0], blocked, ((5, 0), (1, 2), (3, 4)))
    for index, (cycle, pairs) in enumerate(zip(cycles, cycle_pairs)):
        root = cycle[0]
        (outside,) = (w for w in adj[root] if frozenset((w, root)) not in blocked)
        (root_edge,) = adj[root][outside]
        reserved = colors[root_edge]
        root_forbidden = {colors[e] for w, es in adj[outside].items() if w != root
                          for e in es if colors[e] is not None}
        palette = rim_colors([len(adj[u][v]) for u, v in pairs])
        old_root_colors = palette[0] + palette[-1]
        assert len(old_root_colors) == 2
        new_root_colors = ((0, 1), (2, 3))[index] if distance == 1 else tuple(
            c for c in range(6) if c != reserved and c not in root_forbidden)[:2]
        mapping = dict(zip(old_root_colors, new_root_colors))
        mapping.update(zip(
            (c for c in range(5) if c not in old_root_colors),
            (c for c in range(6) if c != reserved and c not in new_root_colors)))
        for (u, v), group in zip(pairs, palette):
            for e, color in zip(adj[u][v], group):
                assert colors[e] is None
                colors[e] = mapping[color]
        for u in cycle[1:]:
            if any(frozenset((u, v)) not in blocked for v in adj[u]):
                rim_incident = {colors[e] for v, es in adj[u].items()
                                if frozenset((u, v)) in blocked for e in es}
                color_tree(adj, colors, u, blocked, pair_palette(reserved, rim_incident))
    assert all(color is not None for color in colors)
    return colors


def base(a, b, distance):
    cycles = (list(range(a)), list(range(a, a+b)))
    rim = tuple(tuple(sorted(pair)) for cycle in cycles
                for pair in zip(cycle, cycle[1:] + cycle[:1]))
    path = [0] + list(range(a+b, a+b+distance-1)) + [a]
    connectors = tuple(tuple(sorted(pair)) for pair in zip(path, path[1:]))
    return rim + connectors, cycles


def verify_cacti(bound):
    grand = Counter()
    for a in range(3, bound-2):
        for b in range(3, bound-a+1):
            for distance in range(1, bound-a-b+2):
                skeleton, cycles = base(a, b, distance)
                n0 = a+b+distance-1
                level = {skeleton}
                for n in range(n0, bound+1):
                    tests = Counter()
                    next_level = set()
                    for g in level:
                        degree = [0] * n
                        for u, v in g:
                            degree[u] += 1
                            degree[v] += 1
                        for edges in weighted(n, g, degree):
                            tests["multigraphs"] += 1
                            tests[f"distance_{distance}"] += 1
                            tests.update(verify(n, edges, color_two_cactus(n, edges, cycles, distance)))
                        if n < bound:
                            for u in range(n):
                                if degree[u] < 3:
                                    next_level.add(g + ((u, n),))
                    level = next_level
                    grand.update(tests)
    print("two-cycle representatives by construction", dict(grand), "through", bound)


if __name__ == "__main__":
    start = monotonic()
    try:
        verify_rims(20)
        verify_cacti(int(sys.argv[1]) if len(sys.argv) > 1 else 10)
        print("all checks completed")
    finally:
        print(f"elapsed {monotonic()-start:.3f}s")
