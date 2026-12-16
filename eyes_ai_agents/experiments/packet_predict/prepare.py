from pathlib import Path
import sys,random,json
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sys.path.insert(0,str(ROOT))
from eyes import load_corpus
def main():
    c=load_corpus();G=sorted(set(zip(c['W1'][30:57],c['E2'][35:62])));S=sorted(set(zip(c['E1'][34:50],c['W1'][34:50])))
    # Partition by exact path length and index under the known rotation edges.
    g=dict(G);incoming=set(g.values());buckets={}
    for x in range(83):
        if x in incoming:continue
        path=[x]
        while path[-1] in g:path.append(g[path[-1]])
        for i,y in enumerate(path):buckets.setdefault((len(path),i),[]).append(y)
    assert sum(map(len,buckets.values()))==83
    rng=random.Random(1044);cases=[(G,S)]
    for i in range(32):
        remap={}
        for group in buckets.values():
            copy=group.copy();rng.shuffle(copy);remap.update(zip(group,copy))
        cases.append((G,sorted((remap[x],remap[y]) for x,y in S)))
    result=[]
    for i,case in enumerate(cases):
        for j,E in enumerate(case):
            for x,y in E:result.append(f'{i} {j} {x} {y}')
    (HERE/'cases.in').write_text('\n'.join(result))
if __name__=='__main__':main()
