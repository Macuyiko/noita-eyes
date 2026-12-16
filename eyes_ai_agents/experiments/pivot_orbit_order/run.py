import itertools
import json
import random
import time
from hashlib import sha256
from pathlib import Path
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
W=[(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33),(0,34,1,34,16)]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']

def sha(p):return sha256(p.read_bytes()).hexdigest()
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')
def canonical(x):return sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def orbit(chart,n=13):
    pairs=list(itertools.combinations(range(n),2));stars=[[] for _ in range(n)]
    aux=[]
    for c,s in enumerate(chart):
        if s>=len(pairs):aux.append(c)
        else:
            for v in pairs[s]:stars[v].append(c)
    return sorted(stars),aux

def physical(rows,chart,deck,windows,n):
    pairs=list(itertools.combinations(range(n),2));words=[]
    for row in rows:
        h=list(deck);word=[]
        for eye in row:
            s=chart[eye]
            if s>=len(pairs):word.append(['aux',eye]);continue
            i,j=sorted(h.index(c) for c in pairs[s])
            if not i:return None
            word.append([i,j]);h[0],h[i],h[j]=h[i],h[j],h[0]
        words.append(word)
    if any(words[a][s:s+l]!=words[b][t:t+l] for a,s,b,t,l in windows):return None
    return words

def build(rows,chart,windows,n):
    model=cp_model.CpModel();pairs=list(itertools.combinations(range(n),2))
    initial=[model.new_int_var(0,n-1,f'initial{c}') for c in range(n)]
    model.add_all_different(initial);allcodes=[]
    for p,row in enumerate(rows):
        positions=initial[:];previous=None;previous_left=None;codes=[]
        for t,c in enumerate(row):
            slot=chart[c]
            if slot>=len(pairs):codes.append(('aux',c));continue
            a,b=pairs[slot];pa,pb=positions[a],positions[b]
            model.add(pa>=1);model.add(pb>=1)
            lo=model.new_int_var(1,n-2,f'lo{p}_{t}');hi=model.new_int_var(2,n-1,f'hi{p}_{t}')
            model.add_min_equality(lo,[pa,pb]);model.add_max_equality(hi,[pa,pb])
            left=model.new_bool_var(f'left{p}_{t}')
            model.add(pa<pb).only_enforce_if(left);model.add(pa>pb).only_enforce_if(left.Not())
            after=positions[:]
            for v,isleft in ((a,left),(b,left.Not())):
                z=model.new_int_var(0,n-2,f'selected{p}_{t}_{v}');after[v]=z
                model.add(z==0).only_enforce_if(isleft);model.add(z==lo).only_enforce_if(isleft.Not())
            for v in (range(n) if previous is None else previous):
                if v in (a,b):continue
                if previous is None:
                    pivot=model.new_bool_var(f'pivot{p}_{t}_{v}')
                    model.add(positions[v]==0).only_enforce_if(pivot)
                    model.add(positions[v]!=0).only_enforce_if(pivot.Not())
                else:pivot=previous_left if v==previous[0] else previous_left.Not()
                z=model.new_int_var(1,n-1,f'oldpivot{p}_{t}_{v}');after[v]=z
                model.add(z==hi).only_enforce_if(pivot);model.add(z==positions[v]).only_enforce_if(pivot.Not())
            model.add_all_different(after);positions=after;previous=(a,b);previous_left=left
            codes.append(('normal',lo,hi))
        allcodes.append(codes)
    for a,s,b,t,l in windows:
        for x,y in zip(allcodes[a][s:s+l],allcodes[b][t:t+l],strict=True):
            if x[0]!=y[0] or (x[0]=='aux' and x[1]!=y[1]):model.add(False)
            elif x[0]=='normal':model.add(x[1]==y[1]);model.add(x[2]==y[2])
    return model,initial

def solve(name,rows,chart,windows,n,limit):
    start=time.monotonic();m,q=build(rows,chart,windows,n);assert not m.validate()
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=16
    solver.parameters.max_time_in_seconds=limit;solver.parameters.random_seed=752
    solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False
    with (HERE/(name+'.log')).open('w') as log:
        solver.log_callback=lambda msg:(log.write(msg+'\n'),log.flush())
        status=solver.solve(m)
    text=(HERE/(name+'.log')).read_text()
    out=dict(name=name,status=solver.status_name(status),seconds=solver.wall_time,
             whole_seconds=time.monotonic()-start,workers=16,limit=limit,
             variables=len(m.proto.variables),constraints=len(m.proto.constraints),
             branches=solver.num_branches,conflicts=solver.num_conflicts,
             search_start_lines=[s for s in text.splitlines() if 'Starting search at' in s],
             log_sha256=sha(HERE/(name+'.log')),model_sha256=sha256(str(m.proto).encode()).hexdigest(),
             rows_sha256=canonical(rows),chart_sha256=canonical(chart),windows=windows)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        pos=[solver.value(x) for x in q];deck=[pos.index(i) for i in range(n)]
        words=physical(rows,chart,deck,windows,n);assert words is not None
        out.update(deck=deck,commands=words,commands_sha256=canonical(words))
    save(name+'.json',out)
    print(name,out['status'],round(out['seconds'],3),'search',bool(out['search_start_lines']),flush=True)
    return out

def main():
    start=time.monotonic();corpus=ROOT/'data/corpus.json'
    raw=json.loads(corpus.read_bytes())['full'];assert sum(map(len,raw.values()))==1036
    sourcespath=ROOT/'experiments/pivot_matched_stutter/sources.json';sources=json.loads(sourcespath.read_bytes())
    oldpath=ROOT/'experiments/pair_lazy_physics/source0.candidates.jsonl'
    newpath=ROOT/'experiments/pivot_entry_recovery/matched_source0.candidates.jsonl'
    oldsource=json.loads((ROOT/'experiments/pair_lazy_physics/sources.json').read_bytes())[0]
    orbit_reports=[];groups=[]
    for path,truth in ((oldpath,oldsource),(newpath,sources[0])):
        candidates=[json.loads(line) for line in path.open()];byorbit={}
        for r in candidates:byorbit.setdefault(canonical(orbit(r['chart'])),[]).append(r)
        truehash=canonical(orbit(truth['chart']))
        orbit_reports.append(dict(path=str(path.relative_to(ROOT)),candidates=len(candidates),orbits=len(byorbit),
                                  multiplicities=sorted([len(v) for v in byorbit.values()],reverse=True),
                                  true_orbit_candidates=len(byorbit.get(truehash,[]))))
        if path==newpath:groups=[v[0] for v in byorbit.values()]
    save('orbit_audit.json',orbit_reports);print('orbit counts',[(r['candidates'],r['orbits'],r['true_orbit_candidates']) for r in orbit_reports],flush=True)
    rng=random.Random(752000);tiny=[]
    for k in range(32):
        n=3+k%3;total=n*(n-1)//2+1;chart=rng.sample(range(total),total)
        rows=[[rng.randrange(total) for _ in range(4)] for _ in range(2)];windows=[(0,1,1,1,2)]
        if k%2==0:
            pairs=list(itertools.combinations(range(n),2));heads=list(itertools.combinations(range(1,n),2))
            deck=rng.sample(range(n),n);inputs=[[rng.randrange(len(heads)+1) for _ in range(4)] for _ in range(2)]
            inputs[1][1:3]=inputs[0][1:3];rows=[]
            for ops in inputs:
                h=deck[:];row=[]
                for op in ops:
                    if op==len(heads):row.append(chart.index(total-1));continue
                    i,j=heads[op];row.append(chart.index(pairs.index(tuple(sorted((h[i],h[j]))))))
                    h[0],h[i],h[j]=h[i],h[j],h[0]
                rows.append(row)
        truth=[d for d in itertools.permutations(range(n)) if physical(rows,chart,d,windows,n) is not None]
        receipt=solve(f'tiny{k:02}',rows,chart,windows,n,5)
        assert receipt['status'] in ('OPTIMAL','INFEASIBLE') and ('deck' in receipt)==bool(truth)
        tiny.append(dict(n=n,chart=chart,rows=rows,windows=windows,oracle_decks=len(truth),receipt=receipt))
    controls=[]
    for i,s in enumerate(sources):
        r=solve(f'known_chart{i}',s['rows'],s['chart'],W,13,60);controls.append(r)
        if 'deck' not in r:break
    candidates=[]
    if len(controls)==2 and all('deck' in r for r in controls):
        for i,c in enumerate(groups):
            r=solve(f'candidate{i}',sources[0]['rows'],c['chart'],W,13,60)
            candidates.append(dict(iteration=c['iteration'],chart=c['chart'],receipt=r))
    files=[corpus,sourcespath,oldpath,newpath,ROOT/'experiments/pair_lazy_physics/sources.json',HERE/'PLAN.md',Path(__file__),HERE/'orbit_audit.json']
    out=dict(tiny=tiny,controls=controls,candidates=candidates,orbit_reports=orbit_reports,
             actual_fit=False,seconds=time.monotonic()-start,
             coordinates='zero-based/header-inclusive/half-open',hashes={str(p.relative_to(ROOT)):sha(p) for p in files})
    save('result.json',out)

if __name__=='__main__':main()
