from three_free_pilot import scan,geometries
from three41sat import *
from three41 import run,sizes
from itertools import permutations,product
Q=Path(__file__)
def main():
    rows=list(json.loads(C.read_bytes())['full'].values())
    old=Q.with_name('three41.json')
    def reord(order):
        return [r[:1]+sum((r[1+16*j:17+16*j] for j in order),[])+r[97:] for r in rows]
    def overlap(rs,t):return sorted({r[t] for r in rs}&{r[t+1] for r in rs})
    previous=reord(json.loads(old.read_bytes())['order'])
    counts=[sum(mask[x]!=mask[(x+1)%3] for x in range(3)) for mask in product([0,1],repeat=3)]
    assert max(counts)==2 and len(overlap(previous,0))==3
    for perm in permutations([3,4,5]):
        if perm==(3,4,5):continue
        order=(0,1,2)+perm
        ctrl=reord(order)
        if all(x!=y for r in ctrl for x,y in zip(r,r[1:])):break
    assert all(r[:49]==s[:49] and Counter(r)==Counter(s) for r,s in zip(rows,ctrl))
    gs=[g for g in geometries(83) if g[1]==(2,0,1)]
    rec=dict(order=order,coordinates='raw0 and raw1 all nine, header inclusive zero based, exposed. First nonidentity suffix permutation without doubles preserving raw[0:49).',overlap=[[overlap(rs,t) for t in (0,1)] for rs in [rows,previous,ctrl]],changes=counts,cohorts=[],free=[],hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (C,Q,P,old,Q.with_name('three_free_pilot.py'),Q.with_name('three41.py'),Q.with_name('three41.c'),Q.with_name('three41dom.c'))})
    with ProcessPoolExecutor(4) as pool:
        for i in [0,1]:
            rs=[r[i:] for r in ctrl]
            buf=pack(rs)
            cases=[];totals=[0]*3
            for g in gs:
                stats,live=run(g,buf)
                assert stats[0]==sizes(*g,41)[0]
                totals=[a+b for a,b in zip(totals,stats)]
                if live:cases.append((i,g,[x[-1] for x in live],rs,3500,None))
            print(i,totals,flush=True)
            out=list(pool.map(solve,cases))
            print(Counter(str(v) for _,_,hs,vs in out for v in vs),flush=True)
            rec['cohorts'].append([totals,out])
        rec['free']=list(pool.map(scan,[(g,i+2,[r[i:] for r in ctrl],None) for g in gs[::110] for i in (0,1)]))
    print(Counter(v['status'] for v in rec['free']))
    Q.with_suffix('.json').write_text(json.dumps(rec))
if __name__=='__main__':main()
