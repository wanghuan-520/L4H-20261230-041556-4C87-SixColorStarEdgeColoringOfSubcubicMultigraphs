from collections import Counter
from pathlib import Path
from time import monotonic
import json,sys
sys.path.insert(0,"..")
from verify_pseudoforest import weighted, verify
from search import solve
from verify_cactus import rim_edges


def census(bound):
    levels = [set() for _ in range(bound+1)]
    levels[1].add(((),0))
    checked = Counter()
    costliest = (0,None)
    for n in range(1,bound+1):
        counts=Counter()
        for skeleton, rings in sorted(levels[n]):
            degree = [0]*n
            for u,v in skeleton:
                degree[u]+=1
                degree[v]+=1
            for edges in weighted(n,skeleton,degree):
                if len(edges) == len(skeleton):
                    continue
                c,nodes=solve(n,edges,5)
                counts[f"rings_{rings}"]+=1
                counts["nodes"]+=nodes
                if c is None:
                    data = {"n":n,"edges":edges,"rings":rings,"nodes":nodes}
                    Path("candidate.json").write_text(json.dumps(data))
                    print("no five colors",data,flush=True)
                    return
                verify(n,edges,c)
                if nodes > costliest[0]:
                    costliest = nodes, (n,edges,c)
            for u in range(n):
                if degree[u]>=3:
                    continue
                if n<bound:
                    levels[n+1].add((skeleton+((u,n),),rings))
                for k in range(3,bound-n+1):
                    child = tuple(range(n,n+k))
                    levels[n+k].add((skeleton+((u,n),)+rim_edges(child),rings+1))
        checked.update(counts)
        print(n,len(levels[n]),dict(counts),flush=True)
    print("completed",bound,dict(checked),flush=True)
    print("costliest",costliest,flush=True)


if __name__=="__main__":
    start=monotonic()
    try:
        census(int(sys.argv[1]))
    finally:
        print(f"elapsed {monotonic()-start:.3f}s",flush=True)
