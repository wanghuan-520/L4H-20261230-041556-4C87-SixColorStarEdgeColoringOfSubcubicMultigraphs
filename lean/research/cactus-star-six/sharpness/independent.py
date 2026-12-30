from itertools import product, permutations

EDGES=((0,1),(0,1),(1,2),(2,3),(2,3),(3,4),(4,0))


def check(colors):
    for a,(u,v) in enumerate(EDGES):
        for b,(w,z) in enumerate(EDGES[:a]):
            if u in (w,z) or v in (w,z):
                if colors[a]==colors[b]: return False
    for v in permutations(range(5)):
        es=[[e for e,p in enumerate(EDGES) if set(p)=={v[i],v[i+1]}] for i in range(4)]
        for a,b,c,d in product(*es):
            if colors[a]==colors[c] and colors[b]==colors[d]: return False
    for v in permutations(range(5),4):
        es=[[e for e,p in enumerate(EDGES) if set(p)=={v[i],v[(i+1)%4]}] for i in range(4)]
        for a,b,c,d in product(*es):
            if colors[a]==colors[c] and colors[b]==colors[d]: return False
    return True


if __name__=="__main__":
    four=sum(check(colors) for colors in product(range(4),repeat=7))
    print("four-color assignments",4**7,"successful",four)
    assert four==0
    witness=(1,2,0,2,4,1,3)
    assert check(witness)
    print("five-color witness",witness)
