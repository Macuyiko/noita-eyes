from flip_audit import *
from math import comb
import numpy as np
p=Path(__file__)
def audit(rows,e,cuts):
    # Homogeneous augmented matrix with independent axis offsets and final RHS.
    mat=np.zeros((len(e),86),dtype=np.int32)
    for i,pair in enumerate(e.values()):
        for (k,t),f in zip(pair,[1,-1]):
            applied=[j for j,(a,b) in enumerate(cuts) if k==a and b<=t]
            mat[i,rows[k][t]]+=f*(-1)**len(applied)
            if applied:mat[i,83+applied[-1]]+=f
            mat[i,85]+=f*t
    mat%=83
    piv=[];r=0
    for j in range(85):
        nz=np.flatnonzero(mat[r:,j])
        if not len(nz):continue
        mat[[r,r+nz[0]]]=mat[[r+nz[0],r]]
        row=mat[r]*pow(int(mat[r,j]),-1,83)%83
        mat=(mat-mat[:,j,None]*row)%83
        mat[r]=row
        piv.append(j);r+=1
    if mat[r:,85].any():return False
    vec=np.eye(86,dtype=np.int32)
    for i,j in enumerate(piv):
        vec[j]=(-mat[i])%83;vec[j,j]=0
    return len(set(x.tobytes() for x in vec[:83]))==83
def main():
    report=[]
    for f,e,limit in [('flip_audit',w,1),('flip_three_key',w|{('H3',28):o['H3',28]},2)]:
        path=p.with_name(f+'.json')
        d=json.loads(path.read_bytes())
        key=d['key']
        assert d['key_hash']==sha256(json.dumps(key).encode()).hexdigest()
        for file,h in d['hashes'].items():
            assert sha256((CORPUS if file==CORPUS.name else p.with_name(file)).read_bytes()).hexdigest()==h
        count=0
        for n in range(limit+1):
            for cuts in combinations_with_replacement(segments(e),n):
                assert not audit(data,e,cuts)
                count+=1
        hits=[];heads={}
        for k,row in data.items():
            pos=[key['deck'].index(i) for i in range(83)]
            for t,x in enumerate(row):
                h=pos[x]
                heads[k,t]=h
                if h==0:hits.append([k,t])
                pos=[(u-1 if h else key['axis']-u)%83 for u in pos]
        assert sorted(hits)==sorted(d['events']) and len(heads)==1036
        assert all(heads[a]==heads[b] for a,b in e.values())
        extra=[i for i,(a,b) in o.items() if heads[a]==heads[b]]
        report.append(dict(events=hits,name=f,hash=sha256(path.read_bytes()).hexdigest(),rejected=count,extra=extra,heads=len(set(heads.values()))))
    print(report)
    p.with_suffix('.json').write_text(json.dumps(dict(report=report,coordinates='raw zero-based header-inclusive, extra offsets relative to named windows',windows=WINDOWS,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in [p,CORPUS]}),indent=1))
if __name__=='__main__':main()
