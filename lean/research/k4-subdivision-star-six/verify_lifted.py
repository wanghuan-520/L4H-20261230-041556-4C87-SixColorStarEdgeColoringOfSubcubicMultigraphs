"""Replay selected full long-arm lifts for every K4 template orbit."""

import json
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path

PAIRS = tuple(combinations(range(4), 2))
PALETTES = {size: tuple(map(frozenset, combinations(range(5), size))) for size in (1, 2)}
PATTERNS = ('11111', '12121', '111111', '112111', '111111111', '121112121')


@lru_cache(maxsize=None)
def long_coloring(pattern, first, last):
    length = len(pattern)
    starts = {0: {first}, 1: {3, 4}, length-2: {3, 4}, length-1: {last}}
    paths = {(): ()}
    for i, multiplicity in enumerate(pattern):
        options = PALETTES[int(multiplicity)]
        advanced = {}
        for palette, (recent, history) in product(options, paths.items()):
            if i in starts and not palette <= starts[i]:
                continue
            if (i == 2 and first in palette) or (i == length-3 and last in palette):
                continue
            if recent and recent[-1] & palette:
                continue
            if len(recent) == 3 and recent[0] & recent[2] and recent[1] & palette:
                continue
            advanced[(recent + (palette,))[-3:]] = history + (palette,)
        paths = advanced
    assert paths, (pattern, first, last)
    return next(iter(paths.values()))


def check_full(row, long_pattern, restrict_short):
    adjacent = [[] for _ in range(4)]
    interior_long_ports = 0

    def vertex():
        adjacent.append([])
        return len(adjacent) - 1

    def add(u, v, palette):
        adjacent[u].append((v, palette))
        adjacent[v].append((u, palette))

    for (a, b), arm, source, short_ports in zip(PAIRS, row['types'], row['palettes'], row['ports']):
        is_long = arm == 'long'
        if is_long:
            internal = long_pattern
            palettes = long_coloring(internal, source[0][0], source[1][0])
            ports = [5] * (len(internal)-1)
        else:
            palettes = tuple(map(frozenset, source))
            internal = arm
            ports = short_ports
            if restrict_short:
                internal = arm.replace('2', '1')
                palettes = tuple(frozenset({min(palette)}) for palette in palettes)
        vertices = [a] + [vertex() for _ in internal[1:]] + [b]
        for u, v, palette, size in zip(vertices, vertices[1:], palettes, internal):
            assert len(palette) == int(size)
            add(u, v, palette)
        for i, (u, color) in enumerate(zip(vertices[1:-1], ports)):
            if internal[i:i+2] == '11':
                add(u, vertex(), frozenset({color}))
                if is_long and 1 <= i < len(internal)-2:
                    interior_long_ports += 1

    for neighbors in adjacent:
        assert sum(len(palette) for _, palette in neighbors) <= 3
        assert all(not a[1] & b[1] for a, b in combinations(neighbors, 2))

    def visit(vertices, word):
        if len(word) == 4:
            a, b, c, d = word
            assert not ((a & c) and (b & d)), (row, long_pattern, vertices, word)
            return 1
        return sum(visit(vertices + (v,), word + (palette,)) for v, palette in adjacent[vertices[-1]]
                   if v not in vertices or (len(word) == 3 and v == vertices[0]))

    return sum(visit((v,), ()) for v in range(len(adjacent))), interior_long_ports


def main():
    rows = json.loads(Path(__file__).with_name('templates.json').read_text())
    for index, pattern in enumerate(PATTERNS):
        traversals = interior_ports = cases_with_long = 0
        for row in rows:
            count, ports = check_full(row, pattern, index % 2 == 0)
            traversals += count
            interior_ports += ports
            cases_with_long += 'long' in row['types']
        print(f'{pattern}: {len(rows)} instances, {cases_with_long} with a long arm; '
              f'{interior_ports} actual interior long-arm ports; {traversals} paths/cycles')


if __name__ == '__main__':
    main()
