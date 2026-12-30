from collections import Counter
from itertools import combinations_with_replacement, product
from pathlib import Path
from time import monotonic
import json,sys
sys.path.insert(0,"..")
from verify_pseudoforest import verify

SHORT=("1","11","111","121","1111","1121","1211")
TYPES=SHORT+("long",)
TABLE=json.loads(Path("templates.json").read_text())


def template_checks():
    expected={",".join(t) for t in combinations_with_replacement(TYPES,3) if t.count("1")<=1}
    assert set(TABLE)==expected
    tested=0
    for key, entries in TABLE.items():
        types=key.split(",")
        edges=[]
        n=2
        option_lists=[]
        for t,word in zip(types,entries):
            if t=="long":
                a,_,b,_=word
                assert a in range(3) and b in range(3)
                edges.extend([(0,n),(n,n+1),(1,n+2),(n+2,n+3)])
                n+=4
                option_lists.append([(a,x,b,y) for x,y in product((3,4),repeat=2)])
            else:
                p=[0]+list(range(n,n+len(t)-1))+[1]
                n+=len(t)-1
                edges.extend((u,v) for (u,v),m in zip(zip(p,p[1:]),t) for _ in range(int(m)))
                assert len(word)==sum(map(int,t))
                option_lists.append([tuple(word)])
        for assignment in product(*option_lists):
            colors=sum(assignment,())
            assert all(c in range(5) for c in colors)
            verify(n,edges,colors)
            tested+=1
    return tested


def options(m):
    if m==1: return ((0,),(1,),(2,),(3,),(4,))
    return tuple((a,b) for a in range(5) for b in range(a+1,5))


def long_arm(s,a,b):
    states={((a,),): ((a,),)}
    for i,m in enumerate(map(int,s[1:]),1):
        nxt={}
        for tail, word in states.items():
            for now in options(m):
                if i==len(s)-1 and now!=(b,): continue
                if i in (1,len(s)-2) and any(c not in (3,4) for c in now): continue
                if i==2 and a in now: continue
                if i==len(s)-1 and b in tail[-2]: continue
                if set(tail[-1]).intersection(now): continue
                if (len(tail)==3 and set(tail[0]).intersection(tail[2]) and
                        set(tail[1]).intersection(now)): continue
                nxt[(tail+(now,))[-3:]]=word+(now,)
        states=nxt
    return sum(next(iter(states.values())),())


def make_theta(arms):
    edges=[]
    colors=[]
    n=2
    ordered=sorted(arms,key=lambda x:TYPES.index(x if len(x)<5 else "long"))
    entries=TABLE[",".join(a if len(a)<5 else "long" for a in ordered)]
    for s,t in zip(ordered,entries):
        word=tuple(t) if len(s)<5 else long_arm(s,t[0],t[2])
        p=[0]+list(range(n,n+len(s)-1))+[1]
        n+=len(s)-1
        edges.extend((u,v) for (u,v),m in zip(zip(p,p[1:]),s) for _ in range(int(m)))
        colors.extend(word)
    deg=Counter(v for e in edges for v in e)
    assert deg[0]==deg[1]==3 and max(deg.values())<=3
    for v in range(2,n):
        if deg[v]==2:
            edges.append((v,n))
            n+=1
            colors.append(5)
    return n,edges,colors


def arms_through(bound):
    yield "1"
    for n in range(2,bound+1):
        for w in product("12",repeat=n-2):
            s="1"+"".join(w)+"1"
            if "22" not in s:
                yield s


if __name__=="__main__":
    start=monotonic()
    try:
        print("templates",len(TABLE),"independent assignments",template_checks(),flush=True)
        bound=int(sys.argv[1]) if len(sys.argv)>1 else 7
        totals=Counter()
        for arms in combinations_with_replacement(arms_through(bound),3):
            if arms.count("1")>1: continue
            n,edges,colors=make_theta(arms)
            totals.update(verify(n,edges,colors))
            totals["theta blocks"]+=1
        print("actual short and long arms through length",bound,dict(totals),flush=True)
    finally:
        print(f"elapsed {monotonic()-start:.3f}s",flush=True)
