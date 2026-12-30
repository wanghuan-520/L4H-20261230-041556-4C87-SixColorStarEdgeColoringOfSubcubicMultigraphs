from itertools import combinations
from time import monotonic

def palettes(m):
    return tuple(frozenset(t) for t in combinations(range(5),m))

def add(suffixes, options):
    result = set()
    for prefix in suffixes:
        for p in options:
            if prefix[-1] & p:
                continue
            if len(prefix) == 3 and prefix[0] & prefix[2] and prefix[1] & p:
                continue
            result.add((prefix + (p,))[-3:])
    return frozenset(result)

def run():
    seeds = set()
    for u, v in ((1,1),(2,1),(1,2)):
        options = [p for p in palettes(u) if p <= {3,4}]
        left = add([(frozenset({0}),)],options)
        right = add(left,[p for p in palettes(v) if 0 not in p])
        seeds.add((v,right))
    assert len(seeds) == 3
    reached = seeds.copy()
    end_tests = 0
    transitions = 0
    while True:
        previous = reached.copy()
        for m, state in previous:
            for q in range(1,4-m):
                reached.add((q,add(state,palettes(q))))
        if previous == reached:
            break
    for m,state in reached:
        for q in range(1,4-m):
            assert (q, add(state,palettes(q))) in reached
            transitions += 1
            penultimate = add(state,[p for p in palettes(q) if p <= {3,4}])
            for last in range(3):
                options = [prefix for prefix in penultimate if last not in prefix[-2]]
                assert add(options,[frozenset({last})])
                end_tests += 1
    print("Independent closure",len(reached),"transitions",transitions,"endings",end_tests)
    assert (len(reached),transitions,end_tests)==(31,51,153)

if __name__=="__main__":
    start = monotonic()
    try:
        run()
    finally:
        print(f"elapsed {monotonic()-start:.3f}s")
