import json
from itertools import combinations, permutations, product
from pathlib import Path

pairs = tuple(combinations(range(4), 2))
arm_types = ("1", "11", "121", "1121", "1211", "long")

def actions():
    for permutation in permutations(range(4)):
        action = []
        for x, y in pairs:
            u, v = permutation[x], permutation[y]
            action.append((pairs.index(tuple(sorted((u, v)))), u > v))
        yield action

def transform(types, action):
    output = [None] * len(pairs)
    for arm, (position, reverse) in zip(types, action):
        output[position] = arm[::-1] if reverse and arm != "long" else arm
    return tuple(output)

def expected_orbits():
    permutations_of_vertices = tuple(actions())
    unseen = set(product(arm_types, repeat=len(pairs)))
    representatives = set()
    while unseen:
        value = min(unseen)
        orbit = {transform(value, action) for action in permutations_of_vertices}
        assert min(orbit) == value
        unseen.difference_update(orbit)
        representatives.add(value)
    return representatives

def verify_graph(row):
    types = tuple(row["types"])
    colors = row["palettes"]
    ports = row["ports"]
    assert len(types) == len(colors) == len(ports) == len(pairs)
    adj = {v: {} for v in range(4)}
    def new_vertex():
        v = len(adj)
        adj[v] = {}
        return v
    def edge(x, y, colors, size, allowed=range(6)):
        assert len(colors) == len(set(colors)) == size
        assert set(colors) <= set(allowed)
        assert y not in adj[x] and x not in adj[y]
        adj[x][y] = adj[y][x] = set(colors)
    for (x, y), arm, palettes, port_colors in zip(pairs, types, colors, ports):
        if arm == "long":
            assert len(palettes) == 2 and port_colors == [5, 5]
            for end, palette in zip((x, y), palettes):
                middle, leaf = new_vertex(), new_vertex()
                edge(end, middle, palette, 1, range(3))
                edge(middle, leaf, [3, 4], 2)
                edge(middle, new_vertex(), [5], 1)
        else:
            assert len(arm) == len(palettes)
            vertices = [x] + [new_vertex() for _ in arm[1:]] + [y]
            for u, v, multiplicity, palette in zip(vertices, vertices[1:], arm, palettes):
                edge(u, v, palette, int(multiplicity))
            assert len(port_colors) == len(vertices) - 2
            for vertex, color in zip(vertices[1:-1], port_colors):
                edge(vertex, new_vertex(), [color], 1)
    for neighbors in adj.values():
        assert all(not p & q for p, q in combinations(neighbors.values(), 2))
    def walk(vertices, palettes):
        if len(palettes) == 4:
            a, b, c, d = palettes
            assert not ((a & c) and (b & d)), (types, vertices, palettes)
            return 1
        start, end = vertices[0], vertices[-1]
        checked = 0
        for vertex, palette in adj[end].items():
            closes = len(palettes) == 3 and vertex == start
            if vertex not in vertices or closes:
                checked += walk(vertices + (vertex,), palettes + (palette,))
        return checked
    return sum(walk((v,), ()) for v in adj)

def main():
    representatives = expected_orbits()
    covered = set()
    checked = 0
    rows = json.loads(Path(__file__).with_name("templates.json").read_text())
    for row in rows:
        types = tuple(row["types"])
        representative = min(transform(types, action) for action in actions())
        assert representative in representatives and representative not in covered
        covered.add(representative)
        checked += verify_graph(row)
    assert covered == representatives, (len(covered), len(representatives))
    print(f"All {len(covered)} template orbits checked; {checked} oriented paths and cycles")

if __name__ == "__main__":
    main()
