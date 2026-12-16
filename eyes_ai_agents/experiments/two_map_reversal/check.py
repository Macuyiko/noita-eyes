import hashlib,itertools,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
r=json.loads((HERE/'result.json').read_bytes())
for p,h in r['hashes'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p
rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
maps={k:{int(x):y for x,y in v.items()} for k,v in r['maps'].items()}
for k,a,s,e,b,t in [('A','E4',68,102,'W4',71),('B','W1',29,57,'E2',34)]:
    assert maps[k]==dict(zip(rows[a][s:e],rows[b][t:t+e-s]))
    for x,site in r['occurrences'][k].items():
        pa,i,pb,j=site;assert rows[pa][i]==int(x) and rows[pb][j]==maps[k][int(x)]
    chain=r['longest_chains'][k];assert len(set(chain))==len(chain) and all(maps[k][x]==y for x,y in zip(chain,chain[1:]))
    longest=0
    for start in maps[k]:
        seen={start};x=start
        while x in maps[k] and maps[k][x] not in seen:x=maps[k][x];seen.add(x)
        longest=max(longest,len(seen))
    assert longest==len(chain)

I=((1,0,0),(0,1,0),(0,0,1))
mat=dict(A=((1,0,1),(0,1,0),(0,0,1)),a=((1,0,-1),(0,1,0),(0,0,1)),
         B=((-1,0,0),(0,1,1),(0,0,1)),b=((-1,0,0),(0,1,-1),(0,0,1)))
def mul(A,B):return tuple(tuple(sum(A[i][k]*B[k][j] for k in range(3)) for j in range(3)) for i in range(3))
def word(w):
    M=I
    for x in w:M=mul(M,mat[x])
    return M
assert mul(mat['B'],mat['A'])==mul(mat['a'],mat['B'])

def certificate(c,maps):
    inverse={k.lower():{v:x for x,v in m.items()} for k,m in maps.items()};allmaps={**maps,**inverse}
    endpoints=[];matrices=[]
    for side in ['left','right']:
        path=c[side]['path'];assert path[0]==c['start'] and len(path)==len(c[side]['word'])+1
        for x,y,letter in zip(path,path[1:],c[side]['word']):assert allmaps[letter][x]==y
        assert path[-1]==c[side]['end'];endpoints.append(path[-1]);matrices.append(word(c[side]['word']))
    assert endpoints[0]!=endpoints[1] and matrices[0]==matrices[1]
    m,n=c['normal_form'];assert matrices[0]==(((-1)**n,0,m),(0,1,n),(0,0,1))

certificate(r['actual']['certificate'],maps)
for control in r['controls']:
    good={k:{int(x):y for x,y in v.items()} for k,v in control['positive'].items()}
    n=control['n'];N=4*n;assert all(sorted(m)==sorted(m.values())==list(range(N)) for m in good.values())
    A=good['A'];B=good['B'];ai={y:x for x,y in A.items()}
    assert all(A[B[x]]==B[ai[x]] for x in range(N))
    assert all(B[B[x]]!=x and B[B[B[B[x]]]]==x for x in range(N))
    assert control['positive_result']['certificate'] is None
    assert control['positive_result']['completed_paths_until_stop']==1457*N
    bad={k:{int(x):y for x,y in v.items()} for k,v in control['negative'].items()};certificate(control['negative_result']['certificate'],bad)
assert r['word_budget']==1+sum(4*3**(length-1) for length in range(1,7))==1457
A=maps['A'];B=maps['B'];bi={y:x for x,y in B.items()}
assert A[bi[63]]==60 and bi[A[63]]==49 and 60!=49
out=dict(status='PASS',source_cells=1036,normalizer_inversion_contradiction=r['actual']['certificate'],
         longest_chain_vertices={k:len(v) for k,v in r['longest_chains'].items()},
         positive_controls=4,negative_controls=4,
         result_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
         checker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
(HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
