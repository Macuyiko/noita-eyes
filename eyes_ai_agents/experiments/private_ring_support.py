"""Single 83-cycle, private start per panel. Cheap exact necessary support gates."""
from pathlib import Path
import json
from hashlib import sha256
from weak_permutation_orbits import CORPUS,ties,components

def bits(seq):
    return sum(1<<x for x in set(seq))
def rotate(m,s):
    s%=83
    return ((m<<s)|(m>>(83-s)))&((1<<83)-1)
def masks(data,pos):
    return {k:bits((pos[x]-t)%83 for t,x in enumerate(row[1:]) if x in pos) for k,row in data.items()}

def scan(data):
    edges=ties(data)
    # 26->21->40->67 versus 26->67 gives 11+x+2y = 30 mod 83.
    needed={('H3',26,21,3),('H5',21,40,5),('H3',40,67,3),('W1S',26,67,30)}
    assert needed<={(name,data[k][t],data[j][u],u-t) for name,es in edges.items() for (k,t),(j,u) in es}
    rows=[]
    for y in range(83):
        x=(19-2*y)%83
        phase={'W1':0,'E2':x,'E4':0,'W4':y}
        blocks=components({(data[k][t],data[j][u],u-t+phase[j]-phase[k]) for es in edges.values() for (k,t),(j,u) in es})
        if any(83 not in lens for _,lens in blocks):continue
        pos=sorted([p for p,_ in blocks],key=lambda p:-len(p))
        groups=[masks(data,p) for p in pos]
        occupied=[bits(v%83 for v in p.values()) for p in pos]
        for z in range(83):
            merged=[g['W1']|rotate(g['E2'],-x)|rotate(g['E4'],-z)|rotate(g['W4'],-z-y) for g in groups]
            lower=max(v.bit_count() for v in merged)
            for i,j in [(0,1),(0,2),(1,2)]:
                lower=max(lower,min((merged[i]|rotate(merged[j],s)).bit_count() for s in range(83) if not occupied[i]&rotate(occupied[j],s)))
            rows.append((x,y,z,lower))
    return rows

if __name__=='__main__':
    data=json.loads(CORPUS.read_bytes())['full']
    rows=scan(data)
    print(len(rows),min(r[-1] for r in rows),sum(r[-1]<=37 for r in rows),flush=True)
    path=Path(__file__)
    path.with_suffix('.json').write_text(json.dumps(dict(bounds=rows,coordinates='raw zero-based header-inclusive, common tick rate, private origins at raw1',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in (path,CORPUS,path.with_name('weak_permutation_orbits.py'),path.with_name('paperclip_hidden_predecessor.py'))})))
