"""Find a small incompatible label set and independently recompute its pair tables."""
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import numpy as np
from pysat.solvers import Cadical195
from naugam_header_root_join import formula,groups,domains,trie


def small_sat(labels,matrices):
    # Each marked card chooses a slot. One disjunction per card is enough:
    # selecting one of several true slots can only remove pair conflicts.
    cnf=[[1+c*83+x for x in range(83)] for c in labels]
    for a,b in combinations(sorted(labels),2):
        mat=matrices[a,b]
        for x in range(83):
            yes=np.flatnonzero(mat[x])
            if len(yes)<83:
                cnf.append([-1-a*83-x,*[1+b*83+int(y) for y in yes]])
                # Positive support requires a functional assignment to b.
    for c in labels:
        # Sequential AMO for this card (private auxiliaries).
        for x in range(83):
            v=1+c*83+x
            u=7000+c*83+x
            cnf.append([-v,u])
            if x:
                cnf.extend(([-(u-1),u],[-v,-(u-1)]))
    with Cadical195(bootstrap_with=cnf) as sat:
        return sat.solve()


def independent(rows,cuts,a,b):
    # Co-rotating positions. A readable slot moves backwards by 8 on every tick.
    # Enumerate actual choices of the read slot. Eliminate the time-independent
    # 'ordinary' moves only when at least one of those choices is available.
    n=83
    X,Y=np.indices((n,n))
    end=X!=Y
    tree=trie(rows)
    def visit(node,t):
        ok=end.copy()
        for c,(ids,child) in node.items():
            allowed=[h for h in range(n) if all((h+8*t+cuts[i])%n<41 for i in ids)]
            below=visit(child,t+1)
            if c==a or c==b:
                active,other=(X,Y) if c==a else (Y,X)
                u=(active+33)%83
                v=np.where(other==u,active,other)
                part=np.isin(active,allowed) & (below[u,v] if c==a else below[v,u])
            else:
                # At fixed h, positions outside h,h+D stay unchanged. Account
                # for all such h in bulk, then update the two partner strips.
                active=np.zeros(n,dtype=int)
                active[allowed]=1
                blocked=active[X]+active[Y]
                p,q=(X-33)%n,(Y-33)%n
                blocked+=active[p]*(p!=Y)+active[q]*(q!=X)
                part=below & (len(allowed)>blocked)
                for h in allowed:
                    z=(h+33)%n
                    cols=(np.arange(n)!=h)&(np.arange(n)!=z)
                    part[z,cols]|=below[h,cols]
                    part[cols,z]|=below[cols,h]
            ok &= part
        return ok
    return visit(tree,0)


if __name__=='__main__':
    src=Path(__file__).resolve().parents[1]/'data/corpus.json'
    full=json.loads(src.read_bytes())['full']
    rows=[r[1:] for r in full.values()]
    headers=[r[0] for r in full.values()]
    cuts=[25*(h-headers[0])%83 for h in headers]
    ds=domains(trie(rows),cuts,83,33,8,41)
    ranked=sorted(range(83),key=lambda c:ds[c].bit_count())
    matrices=dict(groups(rows,cuts,list(combinations(range(83),2))))
    for count in (5,8,12,16,24,40,83):
        core=ranked[:count]
        if not small_sat(core,matrices):
            break
    assert not small_sat(core,matrices)
    for c in core[::-1]:
        trial=[x for x in core if x!=c]
        if not small_sat(trial,matrices):
            core=trial
    print('core',core,flush=True)
    # Independently enumerate assignments in the remaining small binary CSP.
    def assignments(prefix):
        if len(prefix)==len(core):
            return 1
        c=core[len(prefix)]
        valid=set(range(83))
        for a,p in zip(core,prefix):
            mat=matrices[min(a,c),max(a,c)]
            valid &= set(np.flatnonzero(mat[p] if a<c else mat[:,p]))
        return sum(assignments(prefix+[x]) for x in valid)
    assert assignments([])==0
    # Verify tables with a separate coordinate system and transition calculation.
    for a,b in combinations(sorted(core),2):
        mat=independent(rows,cuts,a,b)
        assert np.array_equal(mat,matrices[a,b]),(a,b)
    paths=(src,Path(__file__),Path(__file__).with_name('naugam_header_pair_cuts.py'),Path(__file__).with_name('naugam_relative_cuts.py'))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(core=core,pairs=len(core)*(len(core)-1)//2,
        coordinates='All raw[1,end), external numeric headers, common unknown affine-cut root; independent zero-assignment check.',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths}),indent=1))
