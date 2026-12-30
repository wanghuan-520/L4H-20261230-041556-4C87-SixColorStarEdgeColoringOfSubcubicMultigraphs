from collections import Counter, defaultdict, deque
from itertools import combinations
from time import monotonic
import sys


def graph(vertices, edges):
    adj = [defaultdict(list) for _ in range(vertices)]
    for e, (u, v) in enumerate(edges):
        adj[u][v].append(e)
        adj[v][u].append(e)
    return adj


def assign(vertices, edges):
    if not edges:
        return []
    if vertices == 2 and len(edges) == 3:
        return [0, 1, 2]
    adj = graph(vertices, edges)
    degree = [len(row) for row in adj]
    core = set(range(vertices))
    queue = deque(v for v in core if degree[v] <= 1)
    while queue:
        v = queue.popleft()
        core.remove(v)
        for w in adj[v]:
            if w in core:
                degree[w] -= 1
                if degree[w] == 1:
                    queue.append(w)
    colors = [None] * len(edges)
    stack = []
    if core:
        rim = [min(core)]
        while len(rim) < len(core):
            rim.append(next(w for w in adj[rim[-1]] if w in core and w not in rim))
        rim_edges = [adj[rim[i]][rim[(i+1) % len(rim)]] for i in range(len(rim))]
        if all(len(es) == 1 for es in rim_edges):
            for i, (e,) in enumerate(rim_edges):
                colors[e] = i % 3
            colors[rim_edges[-1][0]] = 3
        else:
            seam = next(i for i, es in enumerate(rim_edges) if len(es) == 2)
            rim_edges = rim_edges[seam:] + rim_edges[:seam]
            singles = []
            for es in rim_edges:
                if len(es) == 2:
                    for e, color in zip(es, (0, 1)):
                        colors[e] = color
                else:
                    singles.append(es[0])
            for i, e in enumerate(singles):
                colors[e] = 2 + i % 3
            if colors[singles[-1]] == colors[singles[0]]:
                colors[singles[-1]] = 3
        for root in rim:
            outside = [w for w in adj[root] if w not in core]
            if outside:
                assert len(outside) == 1 and len(adj[root][outside[0]]) == 1
                rim_colors = {colors[e] for w in adj[root] if w in core for e in adj[root][w]}
                second = tuple(c for c in range(5) if c not in rim_colors)[:2]
                first = (5, next(c for c in range(5) if c not in second))
                third = tuple(c for c in range(6) if c not in first + second)
                stack.append((root, None, 0, (first, second, third)))
    else:
        root = next(v for v in range(vertices) if len(adj[v]) == 1)
        stack.append((root, None, 0, ((0, 1), (2, 3), (4, 5))))
    while stack:
        v, parent, depth, palette = stack.pop()
        uncolored = [(w, e) for w in adj[v] if w != parent and w not in core
                     for e in adj[v][w]]
        assert len(uncolored) <= 2
        for (w, e), color in zip(uncolored, palette[depth % 3]):
            colors[e] = color
        for w in {w for w, _ in uncolored}:
            stack.append((w, v, depth+1, palette))
    assert all(c is not None for c in colors)
    return colors


def verify(vertices, edges, colors):
    adj = graph(vertices, edges)
    for v in range(vertices):
        incident = [colors[e] for es in adj[v].values() for e in es]
        assert len(set(incident)) == len(incident)
    tests = Counter()
    for start in range(vertices):
        stack = [((start,), ())]
        while stack:
            path, word = stack.pop()
            if len(word) == 4:
                tests["paths"] += 1
                assert not (word[0] == word[2] and word[1] == word[3])
                continue
            for w, es in adj[path[-1]].items():
                for e in es:
                    c = colors[e]
                    if w not in path:
                        stack.append((path + (w,), word + (c,)))
                    elif len(word) == 3 and w == start:
                        tests["cycles"] += 1
                        assert not (word[0] == word[2] and word[1] == c)
    return tests


def connected(n, skeleton):
    adj = [set() for _ in range(n)]
    for u, v in skeleton:
        adj[u].add(v)
        adj[v].add(u)
    seen = {0}
    frontier = [0]
    while frontier:
        new = adj[frontier.pop()] - seen
        seen.update(new)
        frontier.extend(new)
    return len(seen) == n, [len(row) for row in adj]


def weighted(n, edges, degree):
    def visit(i, extra):
        if i == len(edges):
            yield edges + tuple(extra)
            return
        u, v = edges[i]
        yield from visit(i+1, extra)
        if degree[u] < 3 and degree[v] < 3:
            degree[u] += 1
            degree[v] += 1
            yield from visit(i+1, extra + [(u, v)])
            degree[u] -= 1
            degree[v] -= 1
    if n == 2:
        yield edges * 3
    yield from visit(0, [])


def main(bound):
    start = monotonic()
    total = Counter()
    try:
        for n in range(1, bound+1):
            tests = Counter()
            possible = list(combinations(range(n), 2))
            for m in [n-1, n]:
                for skeleton in combinations(possible, m):
                    is_connected, degree = connected(n, skeleton)
                    if not is_connected or max(degree) > 3:
                        continue
                    for edges in weighted(n, skeleton, degree):
                        tests["trees" if m == n-1 else "unicyclic"] += 1
                        tests.update(verify(n, edges, assign(n, edges)))
            total.update(tests)
            print(n, dict(tests), flush=True)
        print("total", dict(total), "completed through", bound, flush=True)
    finally:
        print(f"elapsed {monotonic()-start:.3f}s", flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]))
