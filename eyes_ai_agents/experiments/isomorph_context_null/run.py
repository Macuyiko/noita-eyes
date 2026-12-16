import hashlib
import json
import random
from collections import Counter,defaultdict
from pathlib import Path

P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def four(c):return Counter(tuple(a[i:i+4]) for a in c.values() for i in range(len(a)-3))
def repeated(c):return {k:v for k,v in four(c).items() if v>1}
def atoms(a,protected):
    flags=[False]*(len(a)-1)
    for i in range(len(a)-3):
        if tuple(a[i:i+4]) in protected:
            flags[i:i+3]=[True]*3
    flags[:3]=[True]*3
    out=[];i=0
    while i<len(flags):
        j=i+1
        if flags[i]:
            while j<len(flags) and flags[j]:j+=1
        out.append(a[i:j+1]);i=j
    return out
def trail(a,rng,protected):
    paths=atoms(a,protected);prefix=paths[0];rest=paths[1:]
    adj=defaultdict(list)
    for k,v in enumerate(rest):adj[v[0]].append(k)
    for v in adj.values():rng.shuffle(v)
    nodes=[prefix[-1]];edges=[];output=[]
    while nodes:
        v=nodes[-1]
        if adj[v]:
            k=adj[v].pop();edges.append(k);nodes.append(rest[k][-1])
        else:
            nodes.pop()
            if edges:output.append(edges.pop())
    output.reverse();assert len(output)==len(rest)
    result=prefix.copy()
    for k in output:
        assert result[-1]==rest[k][0]
        result.extend(rest[k][1:])
    assert len(result)==len(a)
    return result
def canonical(a):
    d={};return bytes(d.setdefault(x,len(d)) for x in a)
def statistic(c):
    suffix=[(n,i,a[i:],canonical(a[i:])) for n,a in c.items() for i in range(len(a))]
    best={'deranged':dict(length=0,witness=None),'nonliteral':dict(length=0,witness=None)}
    for k,(an,i,a,pa) in enumerate(suffix):
        for bn,j,b,pb in suffix[k+1:]:
            bound=min(len(a),len(b))
            if bound<=min(best['deranged']['length'],best['nonliteral']['length']):continue
            q=0;deranged=0;seen_difference=False;still_deranged=True
            while q<bound and pa[q]==pb[q]:
                differs=a[q]!=b[q];seen_difference|=differs
                still_deranged &= differs
                q+=1
                if still_deranged:deranged=q
            if deranged>best['deranged']['length']:
                best['deranged']=dict(length=deranged,witness=[an,i,bn,j,deranged])
            if seen_difference and q>best['nonliteral']['length']:
                best['nonliteral']=dict(length=q,witness=[an,i,bn,j,q])
    return best
def main():
    raw=(ROOT/'data/corpus.json').read_bytes();assert sha(raw)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    c=json.loads(raw)['full'];assert sum(map(len,c.values()))==1036
    motif=repeated(c);controls=[];seen={json.dumps(c,sort_keys=True)}
    for j in range(16):
        rng=random.Random(233000+j);record=dict(seed=233000+j,status='UNKNOWN_ADMISSION',attempts=0)
        for attempt in range(32):
            out={n:trail(a,rng,motif) for n,a in c.items()}
            changed=sum(x!=y for n in c for x,y in zip(c[n],out[n]))
            key=json.dumps(out,sort_keys=True);record['attempts']=attempt+1
            if changed<64 or key in seen or repeated(out)!=motif:continue
            for n in c:
                assert Counter(c[n])==Counter(out[n]) and Counter(zip(c[n],c[n][1:]))==Counter(zip(out[n],out[n][1:]))
                assert c[n][:4]==out[n][:4] and c[n][-1]==out[n][-1]
            seen.add(key);record.update(status='ADMITTED',changed=changed,full=out);break
        controls.append(record)
    # Controls frozen before any target/control statistic evaluation.
    (P/'controls.json').write_text(json.dumps(controls,indent=2)+'\n')
    source=[(7*i+i//9)%17 for i in range(40)]
    dest=[(x+29)%83 for x in source]
    plant={'A':source,'B':dest};cal=statistic(plant)
    assert cal['deranged']['length']>=40
    dest_bad=dest.copy();dest_bad[1]=dest_bad[0]
    assert canonical(source)!=canonical(dest_bad)
    actual=statistic(c);evaluated=[]
    for record in controls:
        if record['status']=='ADMITTED':
            s=statistic(record['full']);evaluated.append(dict(seed=record['seed'],statistic=s))
            print('control',record['seed'],s['deranged']['length'],s['nonliteral']['length'],flush=True)
    r=dict(input_sha256=sha(raw),plan_sha256=sha((P/'PLAN.md').read_bytes()),code_sha256=sha(Path(__file__).read_bytes()),
           controls_sha256=sha((P/'controls.json').read_bytes()),actual=actual,controls=evaluated,calibration=cal,
           ranks={key:sum(x['statistic'][key]['length']>=actual[key]['length'] for x in evaluated) for key in actual})
    (P/'result.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps(dict(actual=actual,ranks=r['ranks'],admitted=len(evaluated))))
if __name__=='__main__':main()
