from collections import defaultdict
from itertools import combinations


def constraints(vertices, edges):
    adj = [defaultdict(list) for _ in range(vertices)]
    inc = [[] for _ in range(vertices)]
    for e, (u, v) in enumerate(edges):
        adj[u][v].append(e)
        adj[v][u].append(e)
        inc[u].append(e)
        inc[v].append(e)
    pairs = {p for es in inc for p in combinations(es, 2)}
    four = set()
    for start in range(vertices):
        stack = [((start,), ())]
        while stack:
            path, word = stack.pop()
            if len(word) == 4:
                four.add(tuple(sorted((tuple(sorted(word[::2])), tuple(sorted(word[1::2]))))))
                continue
            for w, es in adj[path[-1]].items():
                for e in es:
                    if w not in path:
                        stack.append((path + (w,), word + (e,)))
                    elif len(word) == 3 and w == start:
                        z = word + (e,)
                        four.add(tuple(sorted((tuple(sorted(z[::2])), tuple(sorted(z[1::2]))))))
    return pairs, four


def solve(vertices, edges, q):
    pairs, four = constraints(vertices, edges)
    m = len(edges)
    meets = [[] for _ in edges]
    checks = [[] for _ in edges]
    for a, b in pairs:
        meets[a].append(b)
        meets[b].append(a)
    for (a, c), (b, d) in four:
        checks[a].append((c, b, d))
        checks[c].append((a, b, d))
        checks[b].append((d, a, c))
        checks[d].append((b, a, c))
    colors = [0]*m
    visited = 0

    def search(todo, used):
        nonlocal visited
        visited += 1
        if not todo:
            return tuple(c.bit_length()-1 for c in colors)
        limit = (1 << min(q, used+1))-1
        best = None
        for e in todo:
            forbidden = 0
            for f in meets[e]:
                forbidden |= colors[f]
            for f, g, h in checks[e]:
                if colors[g] and colors[g] == colors[h]:
                    forbidden |= colors[f]
            allowed = limit & ~forbidden
            if not allowed:
                return None
            key = (bin(allowed).count("1"), -len(checks[e]), -len(meets[e]), e)
            if best is None or key < best[0]:
                best = key, e, allowed
        _, e, allowed = best
        rest = todo - {e}
        while allowed:
            color = allowed & -allowed
            allowed -= color
            colors[e] = color
            result = search(rest, max(used, color.bit_length()))
            if result is not None:
                return result
        colors[e] = 0
        return None

    result = search(set(range(m)), 0)
    return result, visited


def check(colors, vertices, edges):
    pairs, four = constraints(vertices, edges)
    return (all(colors[a] != colors[b] for a, b in pairs) and
            all(colors[a] != colors[c] or colors[b] != colors[d] for (a, c), (b, d) in four))


def examples():
    yield "pendant5cycle", 10, tuple((i,(i+1)%5) for i in range(5)) + tuple((i,i+5) for i in range(5))
    yield "two_doubled_triangles", 6, ((0,1),(1,2),(1,2),(2,0),(3,4),(4,5),(4,5),(5,3),(0,3))
    yield "three_doubled_triangles", 10, tuple(
        edge for i in range(1,10,3) for edge in ((0,i),(i,i+1),(i,i+2),(i+1,i+2),(i+1,i+2)))
    for k in range(3,17):
        for doubles in [tuple(range(0,k-1,2)),(0,),()]:
            yield f"cycle{k}x{doubles}", k, tuple(
                (u,(u+1)%k) for u in range(k) for _ in range(1+(u in doubles)))


if __name__ == "__main__":
    for name, vertices, edges in examples():
        results = [solve(vertices, edges, q) for q in [4,5]]
        print(name, [(r is not None, nodes) for r,nodes in results],flush=True)
        for r,_ in results:
            if r:
                assert check(r,vertices,edges)
