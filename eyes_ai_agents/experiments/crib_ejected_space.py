"""Lower bound and exact membership capacity when each space ejects its emitted card."""
from pathlib import Path
import hashlib
import json
from ortools.sat.python import cp_model
from crib_fixed_space_crossing import QUOTE

HERE=Path(__file__).resolve().parent


def forced(txt,ct):
    space={' '};reasons=[]
    while True:
        old=space.copy();last={}
        for j,c in enumerate(ct):
            if c in last:
                i=last[c]
                if txt[i]!=' ' and txt[i] in space and txt[j] not in space:
                    space.add(txt[j]);reasons.append((i,j))
                if ' ' not in txt[i:j] and txt[j] in space and txt[i] not in space:
                    space.add(txt[i]);reasons.append((j,i))
            last[c]=j
        if old==space:break
    live=set();best=set();when=0
    for j,(a,c) in enumerate(zip(txt,ct)):
        if a in space:live.add(c)
        if len(live)>len(best):best=live.copy();when=j
        if a==' ':live.discard(c)
    return dict(chars=sorted(space),links=reasons,required=sorted(best),raw=when)


def capacity(txt,ct,n,cert):
    segments=[[]]
    for a,c in zip(txt,ct):
        segments[-1].append((a,c))
        if a==' ':segments.append([])
    m=cp_model.CpModel()
    group={a:m.NewBoolVar('') for a in set(txt)}
    for a in cert['chars']:m.Add(group[a]==1)
    K=m.NewIntVar(len(cert['required']),n-1,'capacity');m.Minimize(K)
    m.Add(sum(group.values())<=K);m.Add(len(group)-sum(group.values())<=n-K)
    used=sorted(set(ct));free=sorted(set(range(n))-set(used))
    states=[];unseen=[]
    for cells in segments:
        state={c:m.NewBoolVar('') for c in used}
        extra=m.NewIntVar(0,len(free),'')
        m.Add(sum(state.values())+extra==K)
        for a,c in cells:m.Add(group[a]==state[c])
        states.append(state);unseen.append(extra)
    for i,(before,after) in enumerate(zip(states,states[1:])):
        emitted=segments[i][-1][1]
        m.Add(after[emitted]==0)
        for c in used:
            if c!=emitted:m.Add(before[c]<=after[c])
        m.Add(unseen[i]<=unseen[i+1])
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=16;solver.parameters.max_time_in_seconds=15
    status=solver.Solve(m)
    result=dict(status=solver.StatusName(status),lower=max(len(cert['required']),int(solver.BestObjectiveBound())))
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        sets=[{c for c in used if solver.Value(s[c])}|set(free[:solver.Value(u)]) for s,u in zip(states,unseen)]
        chars={a for a in group if solver.Value(group[a])}
        k=solver.Value(K)
        assert all(len(s)==k and all((a in chars)==(c in s) for a,c in cells) for s,cells in zip(sets,segments))
        assert all(a-b=={seg[-1][1]} and len(b-a)==1 for a,b,seg in zip(sets,sets[1:],segments))
        result.update(upper=k,letters=sorted(chars),initial=sorted(sets[0]),exchanges=[[sorted(a-b),sorted(b-a)] for a,b in zip(sets,sets[1:])])
    return result


def main():
    source=HERE.parent/'data/corpus.json';data=json.loads(source.read_bytes())['full'];assert sum(map(len,data.values()))==1036
    row=data['E3'];txt=QUOTE.replace('\n',' ')[41:41+len(row)]
    records=[]
    for shift in (0,1,7,17,34,51,68,85,119):
        stream=row[shift:]+row[:shift];cert=forced(txt,stream)
        opt=capacity(txt,stream,83,cert)
        records.append(dict(shift=shift,forced=cert,opt=opt));print(shift,len(cert['required']),opt['status'],opt.get('upper'),flush=True)
    # A real fixed-head cipher whose space transposes the head and a reserve.
    import random
    controls=[]
    for seed in range(8):
        rng=random.Random(1625+seed);n=83;k=41+seed%2
        heads=dict(zip(sorted(set(txt)),rng.sample(range(n),len(set(txt)))))
        if heads[' ']>=k:
            h=heads[' '];heads={a:(0 if x==h else h if x==0 else x) for a,x in heads.items()}
        root=rng.sample(range(n),n);deck=root.copy()
        rows={a:rng.sample(range(k),k)+rng.sample(range(k,n),n-k) for a in heads}
        perm=list(range(n));x=heads[' '];y=rng.randrange(k,n);perm[x],perm[y]=y,x;rows[' ']=perm
        trace=[]
        for a in txt:trace.append(deck[heads[a]]);deck=[deck[x] for x in rows[a]]
        cert=forced(txt,trace)
        assert len(cert['required'])<=k and all(heads[a]<k for a in cert['chars'])
        controls.append(hashlib.sha256(json.dumps([root,rows,heads]).encode()).hexdigest())
    files=[source,Path(__file__),HERE/'naugam_transcribing_scan.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=records,controls=controls,raw='E3[0:137) source offset41',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()
