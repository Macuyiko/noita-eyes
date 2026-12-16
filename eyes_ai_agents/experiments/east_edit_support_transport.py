import itertools,json
from collections import Counter
from hashlib import sha256
from pathlib import Path
from east_edit_joint_two_swaps import anchors,candidates,transform,bijection

def feasible_z(aa,bb,west,i,j):
    base=bijection((bb[t],aa[t]) for t in range(45) if t not in (i,j))
    westmap=bijection((west[t],aa[t]) for t in range(8,45) if t!=i)
    if base is None or westmap is None or bijection(zip(west[:8],aa[:8])) is None:return
    free=set(range(83))-{aa[i]}
    for f,k in ((base,bb[i]),(westmap,west[i])):
        if k in f:free&={f[k]}
        else:free-=set(f.values())
    for z in free:
        f={**base,bb[i]:z}
        if f.get(bb[j])!=aa[j]:
            yield f

def completions(f,V,U,forbid,maximum):
    # All unassigned slots connect freely except for one forbidden edit edge.
    # Enumerate assignments on the <=4 support labels, quotienting unused
    # targets by membership in U and by the one distinguished forbidden value.
    missing=sorted(V-f.keys())
    free=set(range(83))-set(f.values())
    x,y=forbid
    reps=[]
    for group in (free&U,free-U):
        reps.extend(sorted(group-{y})[:len(missing)])
        if y in group:reps.append(y)
    vals=set()
    for dest in itertools.permutations(reps,len(missing)):
        if any(a==x and b==y for a,b in zip(missing,dest)):continue
        count=sum(f[a] in U for a in V if a in f)+sum(b in U for b in dest)
        vals.add(count)
        if count==maximum:return vals
    return vals

if __name__=='__main__':
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'east_edit_joint_two_swaps.json',here/'east_edit_joint_two_swaps.py',here/'frozen_map_fork_rank.py',Path(__file__)]
    rows=json.loads(files[0].read_bytes())['full'];a=rows['E4'][57:102];b=rows['E5'][58:103];w=rows['W4'][59:67]+rows['W4'][68:105];i,j=10,41
    ra=candidates([anchors(a,w,i,8,45),anchors(a,b,i,0,j)])[1]
    rb=candidates([anchors(b,w,j,8,45),anchors(b,a,j,i+1,45)])[1]
    counts=Counter();examples={};total=0
    for pa,pb in itertools.product(ra,rb):
        aa=transform(a,i,pa);bb=transform(b,j,pb)
        target=min(len(pa),len(pb));best=-1
        for f in feasible_z(aa,bb,w,i,j):
            scores=completions(f,set(pb),set(pa),(bb[j],aa[j]),target)
            if scores:best=max(best,max(scores))
            if best==target:break
        if best<0:continue
        total+=1
        key=str((len(pa),len(pb),best))
        counts[key]+=1;examples.setdefault(key,[pa,pb])
    assert total==2352
    print(counts)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=counts,examples=examples,total=total,coords='Raw0 E4[57:102), E5[58:103), W4[59:105) skipping raw67; edits E4 raw67 and E5 raw99. Chart direction actual to baseline template. E4 baseline identity, F maps E5 baseline labels into E4 baseline frame. Keys=(E4 moved size,E5 moved size,maximum common moved labels over all valid chart completions); strict edited inputs. Free labels quotient by membership and one forbidden image; more than one free unused label always remains.',hashes={str(p.relative_to(here.parent)):sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
