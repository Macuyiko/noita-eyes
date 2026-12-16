import hashlib,itertools,json,random
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
ALPH=('A','a','B','b');INV=dict(A='a',a='A',B='b',b='B')

def words():
    out=[()];front=[()]
    for length in range(1,7):
        front=[w+(x,) for w in front for x in ALPH if not w or INV[x]!=w[-1]];out.extend(front)
    return out

def normal(w):
    m=n=0
    for x in w:
        if x in 'Aa':m+=(1 if x=='A' else -1)*(-1 if n%2 else 1)
        else:n+=1 if x=='B' else -1
    return m,n

def test(maps):
    edges={k:dict(v) for k,v in maps.items()}
    for letter in ['A','B']:
        assert len(set(edges[letter].values()))==len(edges[letter])
        edges[INV[letter]]={v:k for k,v in edges[letter].items()}
    starts=sorted({v for m in edges.values() for pair in m.items() for v in pair});known={};traversals=0;certificate=None
    for w in words():
        nf=normal(w)
        for start in starts:
            x=start;path=[x]
            for letter in w:
                if x not in edges[letter]:break
                x=edges[letter][x];path.append(x)
            else:
                traversals+=1;key=(nf,start)
                if key in known and known[key][1]!=x:
                    before,y,ypath=known[key];certificate=dict(start=start,normal_form=list(nf),left=dict(word=''.join(before),end=y,path=ypath),right=dict(word=''.join(w),end=x,path=path));return dict(certificate=certificate,completed_paths_until_stop=traversals)
                known[key]=(w,x,path)
    return dict(certificate=None,completed_paths_until_stop=traversals)

def longest(m):
    paths=[]
    for start in sorted(m):
        path=[start]
        while path[-1] in m and m[path[-1]] not in path:path.append(m[path[-1]])
        paths.append(path)
    return max(paths,key=len)

def main():
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    maps={};occ={}
    for name,a,s,e,b,t in [('A','E4',68,102,'W4',71),('B','W1',29,57,'E2',34)]:
        m={};sites={}
        for i in range(e-s):
            x,y=rows[a][s+i],rows[b][t+i];assert x not in m or m[x]==y;m[x]=y;sites.setdefault(x,[a,s+i,b,t+i])
        maps[name]=m;occ[name]=sites
    actual=test(maps);chains={k:longest(m) for k,m in maps.items()}
    A=maps['A'];B=maps['B'];bi={v:k for k,v in B.items()}
    square=dict(left=[63,bi[63],A[bi[63]]],right=[63,A[63],bi[A[63]]]);assert square==dict(left=[63,13,60],right=[63,31,49])
    controls=[]
    for i,n in enumerate([4,5,7,11]):
        N=4*n;A={};B={}
        for layer in range(2):
            for x in range(2*n):
                point=layer*2*n+x
                A[point]=layer*2*n+(x+(1 if layer==0 else -1))%(2*n)
                B[point]=(1-layer)*2*n+(x+(n if layer else 0))%(2*n)
        good=dict(A=A,B=B);g=test(good);assert g['certificate'] is None
        rng=random.Random(788000+i);bad=dict(A=dict(enumerate(rng.sample(range(N),N))),B=dict(enumerate(rng.sample(range(N),N))))
        controls.append(dict(n=n,positive=good,positive_result=g,negative=bad,negative_result=test(bad)))
    out=dict(hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in ['data/corpus.json','experiments/two_map_reversal/PLAN.md','experiments/two_map_reversal/run.py']},
        maps=maps,occurrences=occ,longest_chains=chains,commutation_square=square,word_budget=len(words()),actual=actual,controls=controls)
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(dict(actual=actual,chains=chains,controls=[dict(n=c['n'],positive=c['positive_result']['certificate'],negative=c['negative_result']['certificate']) for c in controls]),indent=2))

if __name__=='__main__':main()
