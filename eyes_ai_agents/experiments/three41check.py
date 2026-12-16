from three41sat import *
from three41 import geometries,sizes
from seeded_row_pair_classes import cycles
Q=Path(__file__)
def main():
    first=Q.with_name('three41.json')
    second=Q.with_name('three41sat.json')
    audit=Q.with_name('three41audit.json')
    src=json.loads(first.read_bytes())
    sat=json.loads(second.read_bytes())
    for data in [src,sat,json.loads(audit.read_bytes())]:
        for name,val in data['hashes'].items():
            f=C if name==C.name else Q.with_name(name)
            assert hashlib.sha256(f.read_bytes()).hexdigest()==val
    gs=[g for g in geometries(83) if all(len(cycles(m))==1 for m in expand(*g))]
    assert gs==[g for g in geometries(83) if list(g[1])==[2,0,1]]
    total=sum(sizes(*g,41)[0] for g in gs)
    def key(g,h):return tuple(sum(map(list,g),[]))+(h,)
    counts=[]
    for i,c in enumerate(src['cohorts']):
        expected=Counter(key(x[:3],x[3]) for x in c['live'] if x[1]==[2,0,1])
        actual=Counter(key(g,h) for j,g,hs,vs in sat['results'] if i==j for h,v in zip(hs,vs,strict=True) if v=='False')
        assert expected==actual
        counts.append(sum(actual.values()))
    plant=[hashlib.sha256(json.dumps(z).encode()).hexdigest() for z in sat['results'] if z[0]==-1 and isinstance(z[3][0],list)]
    assert len(plant)==14
    out=dict(geometries=len(gs),layouts=total,unsat_after_match=counts,plant_hashes=plant,coordinates=src['coordinates'],hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in [Q,first,second,audit,C]})
    print(len(gs),total,counts)
    Q.with_suffix('.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':main()
