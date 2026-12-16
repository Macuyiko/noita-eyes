import json
from hashlib import sha256
from pathlib import Path
from collections import defaultdict,deque
from whole_clock_tied_trigger import solve

def collision(rows,edges):
    g=defaultdict(list)
    for a,t,b,u in edges:
        l=(a,rows[a][t]);r=(b,rows[b][u])
        g[l].append((r,t-u,[a,t,b,u]));g[r].append((l,u-t,[b,u,a,t]))
    best=None
    for start in list(g):
        q=deque([(start,0,{start},[])])
        while q:
            v,d,visited,trace=q.popleft()
            if v!=start and v[0]==start[0] and d==0:
                if best is None or len(trace)<len(best['walk']):best=dict(labels=[start,v],walk=trace)
                break
            if best and len(trace)>=len(best['walk']):continue
            for z,k,edge in g[v]:
                if z not in visited:q.append((z,d+k,visited|{z},trace+[edge]))
    return best

if __name__=='__main__':
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'whole_clock_tied_trigger.py',here/'whole_clock_tie_certificates.json',Path(__file__)]
    p=json.loads(files[0].read_bytes())['full']
    base=[('E5',i,'W4',i+1+(i>=66)) for i in range(33,99)]
    assert not collision(p,base)
    cert={}
    for i in range(1,21):
        assert p['E5'][i]==p['W4'][i]
        why=collision(p,base+[('E5',i,'W4',i)])
        if why:cert[i]=why
    ties=base+[('E5',i,'W4',i) for i in range(1,21) if i not in cert]
    omit=json.loads(files[2].read_bytes())['omitted']
    opt=[('E4',i,'W4',i+3) for i in range(68,102) if i not in omit]+[('E2',i,'E2',i+35) for i in range(39,71)]
    results={}
    for name,more in [('joint',opt),('opening',[])]:
        r=solve(p,ties+more,{'E3':[44],'W3':[80]},6,45,here/('two_cut_opening_'+name+'.log'))
        results[name]=r;print(name,r['status'],len(r.get('readable',[])))
        if 'roots' in r:break
    print(sorted(cert))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,certificates=cert,coords='Four raw E5/W4 equal-output cells separately force distinct input heads for ANY fixed ordinary permutation continuously applied in E5/W4, including insertion, given 66 ties; exact integer zero, private initial decks. Witness attempts for other 16, full nine +1/+6 rule as N2028. Exposed corpus.',hashes={str(f.relative_to(here.parent)):sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
