import itertools,json
from pathlib import Path
from hashlib import sha256
from frozen_map_fork_rank import rank,bijection
from bridge_cayley_distance.run import optimum,distance

def complete(p):
    p=dict(p);missing=sorted(set(range(83))-set(p.values()))
    p.update(zip(sorted(set(range(83))-set(p)),missing,strict=True))
    return [p[i] for i in range(83)]

def search(a,b,w,i,j,limit):
    # E4 starts as the identity by a global renaming of latent labels.
    for pair in itertools.combinations(range(83),2):
        u,v=pair
        template=[x if t<=i else v if x==u else u if x==v else x for t,x in enumerate(a)]
        if any(bijection((w[t],template[t]) for t in rg if t!=i) is None for rg in (range(8),range(8,45))):continue
        for z in range(83):
            if z==a[i]:continue
            template[i]=z
            wm=[bijection(zip(w[sl],template[sl])) for sl in (slice(0,8),slice(8,None))]
            if None in wm:continue
            left=bijection(zip(b[:j],template[:j]));right=bijection(zip(b[j+1:],template[j+1:]))
            if left is None or right is None or rank(left,right)>limit:continue
            for y in range(83):
                if y==template[j]:continue
                l=bijection([*left.items(),(b[j],y)])
                if l is None or rank(l,right)>limit:continue
                opt=optimum(l,right,83)
                assert opt['minimum']==rank(l,right)
                e,f=opt['witness'];west=list(map(complete,wm))
                for t in range(45):
                    entry=a[t] if t<=i else v if a[t]==u else u if a[t]==v else a[t]
                    assert (entry==template[t])==(t!=i)
                    assert ((e if t<=j else f)[b[t]]==template[t])==(t!=j)
                    assert west[int(t>=8)][w[t]]==template[t]
                return dict(e4_swap=pair,e5_distance=distance(e,f),e5_maps=[e,f],west_maps=west,template=template.copy(),e4_edit=i+57,e5_edit=j+58)
    return None

if __name__=='__main__':
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'triple_branch_gap.json',here/'frozen_map_fork_rank.py',here/'bridge_cayley_distance/run.py',Path(__file__)]
    rows=json.loads(files[0].read_bytes())['full']
    a=rows['E4'][57:102];b=rows['E5'][58:103];w=rows['W4'][59:67]+rows['W4'][68:105]
    sols=next(r['solutions'] for r in json.loads(files[1].read_bytes())['results'] if r['w4_omitted']==67)
    bounds=[]
    for sol in sols:
        ii,jj=[next(t for t,k in sol if k==track) for track in (0,2)]
        costs=[rank(bijection(zip(x[8:k],w[8:k])),bijection(zip(x[k+1:],w[k+1:]))) for x,k in ((a,ii),(b,jj))]
        bounds.append(dict(e4=ii+57,e5=jj+58,costs=costs))
    best=min(sum(r['costs']) for r in bounds);close=[r for r in bounds if sum(r['costs'])==best]
    wins=[search(a,b,w,r['e4']-57,r['e5']-58,r['costs'][1]) for r in close]
    print(best,close,[None if r is None else (r['e4_swap'],r['e5_distance']) for r in wins])
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(bounds=bounds,joint_witnesses=wins,coords='Raw0 E4[57:102), E5[58:103), W4[59:105) with 67 omitted; N1443 conditional two-edit placements. After W4 insertion its constant chart anchors separate East lower bounds. Each pre-edit chart reads the edited input, distinct from the aligned template. Witness charts are relative bijections, no whole-cipher key.',hashes={str(p.relative_to(here.parent)):sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
