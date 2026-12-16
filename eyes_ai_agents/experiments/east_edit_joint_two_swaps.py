import itertools,json
from collections import Counter
from hashlib import sha256
from pathlib import Path
import numpy as np
from frozen_map_fork_rank import rank,bijection
from east_edit_chart_swaps import canonical,compatible,westepochs,testsmall

def anchors(x,y,k,lo,hi):
    return bijection(zip(x[lo:k],y[lo:k])),bijection(zip(x[k+1:hi],y[k+1:hi]))

def candidates(views):
    moved=set()
    for before,after in views:
        rev={y:x for x,y in before.items()}
        for x,y in after.items():
            if x in before and before[x]!=y:moved.add(x)
            if y in rev and rev[y]!=x:moved.update([x,rev[y]])
    good=[]
    for size in (3,4):
        if len(moved)>size:continue
        for extra in itertools.combinations(sorted(set(range(83))-moved),size-len(moved)):
            pts=sorted(moved|set(extra));a,b,c=pts[:3]
            if size==3:images=[(b,c,a),(c,a,b)]
            else:
                d=pts[3];images=[(b,a,d,c),(c,d,a,b),(d,c,b,a)]
            for image in images:
                ren=dict(zip(pts,image))
                if all(bijection([*p.items(),*((ren.get(x,x),y) for x,y in q.items())]) is not None for p,q in views):
                    good.append(ren)
    return sorted(moved),good

def transform(x,k,ren):
    return x[:k+1]+[ren.get(c,c) for c in x[k+1:]]

if __name__=='__main__':
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'triple_branch_gap.json',here/'east_edit_chart_swaps.py',here/'frozen_map_fork_rank.py',Path(__file__)]
    rows=json.loads(files[0].read_bytes())['full']
    a=rows['E4'][57:102];b=rows['E5'][58:103];w=rows['W4'][59:67]+rows['W4'][68:105];ww=westepochs(w,8)
    sols=next(r['solutions'] for r in json.loads(files[1].read_bytes())['results'] if r['w4_omitted']==67)
    bounds=[];survivors=[];witnesses=[]
    for sol in sols:
        i,j=[next(t for t,k in sol if k==track) for track in (0,2)]
        va=[anchors(a,w,i,8,45),anchors(a,b,i,0,j)]
        vb=[anchors(b,w,j,8,45),anchors(b,a,j,i+1,45)]
        lower=[max(rank(*x) for x in vs) for vs in (va,vb)]
        bounds.append(dict(e4=57+i,e5=58+j,lower=lower))
        if max(lower)>2:continue
        assert lower==[2,2]
        ma,ra=candidates(va);mb,rb=candidates(vb)
        local=dict(e4=57+i,e5=58+j,mandatory=[ma,mb],choices=[len(ra),len(rb)],examples=[ra[:3],rb[:3]],strict=0,loose=0)
        for pa,pb in itertools.product(ra,rb):
            aa=np.array(canonical(transform(a,i,pa)));bb=np.array(canonical(transform(b,j,pb)))
            if compatible(aa,bb,ww,i,j,False):local['loose']+=1
            if compatible(aa,bb,ww,i,j,True):
                local['strict']+=1
                if len(witnesses)<10:witnesses.append(dict(e4=pa,e5=pb))
        survivors.append(local)
    print(Counter(tuple(v['lower']) for v in bounds),survivors,witnesses[:1],flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(bounds=bounds,local=survivors,witnesses=witnesses,oracle=testsmall(),coords='Raw0 E4[57:102), E5[58:103), W4[59:105) skipping raw67; same 120 N1443 conditional two-edit placements, arbitrary charts before the slice. West chart arbitrary across gap. Pre-chart reads edited cell then change. All transposition-distance-two permutations are 3-cycles or two disjoint swaps. Exact support enumeration under both local anchor maps then three-panel replay test.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
