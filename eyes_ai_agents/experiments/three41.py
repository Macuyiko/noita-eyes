import ctypes as ct, hashlib,json,random,tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from three_cycle_saturated import geometries,expand,ROOT
from three_cycle_width_coverage import sizes
from three_cycle_card_matching import match
P=Path(__file__)
C=ROOT/'data/corpus.json'
lib=ct.CDLL(str(Path(tempfile.gettempdir())/'eyes_three41.dll'))
def pack(rows):
    v=[]
    for c in sorted(range(83),key=lambda c:-sum(r.count(c) for r in rows)):
        rr=[]
        for r in rows:
            a=[-1]+[i for i,x in enumerate(r) if x==c]
            if len(a)>1:rr.append([len(a)-1]+[j-i-1 for i,j in zip(a,a[1:])][::-1])
        v.extend([c,len(rr)]+sum(sorted(rr,reverse=True),[]))
    return bytes(v)
def run(g,buf,pin=None):
    out=(ct.c_uint64*40000)();stats=(ct.c_int*3)()
    lib.run(bytes(sum(map(tuple,g),())),buf,out,stats,None if pin is None else (ct.c_uint64*2)(pin,pin>>64))
    assert stats[2]<=20000
    return list(stats),[(*g,out[2*i]+(out[2*i+1]<<64)) for i in range(stats[2])]
def main():
    rows=list(json.loads(C.read_bytes())['full'].values())
    old=P.with_name('three_cycle_saturated.json')
    order=json.loads(old.read_bytes())['order']
    ctrl=[r[:1]+sum((r[1+16*j:17+16*j] for j in order),[])+r[97:] for r in rows]
    gs=list(geometries(83))
    expected=[sizes(*g,41)[0] for g in gs]
    report=dict(hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in [P,P.with_suffix('.c'),C,old]+[P.with_name(n+'.py') for n in ('three_cycle_saturated','three_cycle_width_coverage','seeded_row_pair_classes','three_cycle_card_matching')]},coordinates="raw0 or raw1 through end, zero based header inclusive, exposed; cohorts raw0 raw1 ctrl0 ctrl1",order=order,cohorts=[])
    for i,rs in enumerate([rows,rows,ctrl,ctrl]):
        buf=pack([r[i%2:] for r in rs])
        with ThreadPoolExecutor(12) as pool:
            z=list(pool.map(lambda g:run(g,buf),gs))
        assert [x[0][0] for x in z]==expected
        totals=list(map(sum,zip(*(x[0] for x in z))))
        live=sum((x[1] for x in z),[])
        print(i,totals,flush=True)
        report['cohorts'].append(dict(totals=totals,live=live))
        P.with_suffix('.json').write_text(json.dumps(report))
if __name__=='__main__':main()
