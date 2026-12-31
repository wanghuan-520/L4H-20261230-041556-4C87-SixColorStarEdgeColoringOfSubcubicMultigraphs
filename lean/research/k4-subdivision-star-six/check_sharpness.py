from itertools import combinations, product

# Subdivide the edge 2–3 of K4 with the new vertex 4.
edges = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 4), (3, 4)]
edge_index = {edge: i for i, edge in enumerate(edges)}
adjacent = [(i, j) for i, j in combinations(range(len(edges)), 2)
            if set(edges[i]) & set(edges[j])]

def walks(vertices, path):
    if len(path) == 4:
        yield path
        return
    for v in range(5):
        edge = tuple(sorted((vertices[-1], v)))
        closes = len(path) == 3 and v == vertices[0]
        if edge in edge_index and (v not in vertices or closes):
            yield from walks(vertices + (v,), path + (edge_index[edge],))

words = tuple(path for x in range(5) for path in walks((x,), ()))

def valid_star(colored):
    return all(colored[a] != colored[c] or colored[b] != colored[d]
               for a, b, c, d in words)

proper = 0
success = 0
for colors in product(range(5), repeat=len(edges)):
    if all(colors[i] != colors[j] for i, j in adjacent):
        proper += 1
        success += valid_star(colors)
assert (proper, success) == (proper, 0) and proper > 0
print(f"Subdivided K4: {5 ** len(edges)} assignments, {proper} proper, "
      f"{success} star; {len(words)} oriented paths and cycles.")
