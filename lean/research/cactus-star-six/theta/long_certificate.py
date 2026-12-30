"""Check the finite-state certificate for all path lengths at least five."""
from collections import deque
from itertools import combinations

ALL = {size: tuple(sum(1 << c for c in s) for s in combinations(range(5), size))
       for size in (1, 2)}
SECOND = {1: (8, 16), 2: (24,)}


def advance(states, allowed):
    out = set()
    for word in states:
        for new in allowed:
            if word[-1] & new:
                continue
            if len(word) == 3 and word[0] & word[2] and word[1] & new:
                continue
            out.add((word + (new,))[-3:])
    return frozenset(out)


def main():
    # The first edge has color 0. The constrained second and the first
    # unrestricted interior position are now consumed.
    seeds = []
    for second in (1, 2):
        for third in (1, 2):
            if second + third <= 3:
                pref = advance(advance({(1,)}, SECOND[second]), ALL[third])
                seeds.append((third, frozenset(s for s in pref if not s[0] & s[2])))
    seen = set(seeds)
    queue = deque(seeds)
    tested_ends = 0
    edges = 0
    max_width = 0
    while queue:
        last, states = queue.popleft()
        max_width = max(max_width, len(states))
        for extra in (1, 2):
            if extra + last > 3:
                continue
            penultimate = advance(states, SECOND[extra])
            for final in (1, 2, 4):
                ending = (s for s in penultimate if not s[-2] & final)
                assert advance(ending, (final,)), (last, states, extra, final)
                tested_ends += 1
            nxt = (extra, advance(states, ALL[extra]))
            edges += 1
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    print("seeds",len(seeds),"closed states",len(seen),"transitions",edges)
    print("checked endings",tested_ends,"largest set of suffixes",max_width)


if __name__=="__main__":
    main()
