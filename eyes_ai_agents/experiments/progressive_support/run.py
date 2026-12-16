import hashlib,importlib.util,itertools,json,random,subprocess,sys,time
from pathlib import Path
from ortools.sat.python import cp_model
P=Path(__file__).resolve().parent;ROOT=P.parents[1];DEP=ROOT/'experiments/progressive_identifiability/run.py'
spec=importlib.util.spec_from_file_location('conditional_progressive',DEP);conditional=importlib.util.module_from_spec(spec);spec.loader.exec_module(conditional)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,d):Path(p).write_text(json.dumps(d,indent=2)+'\n')
def patterns(data,n):
    out=set()
    for row in data:
        for c in set(row):
            base={(-t)%n for t,v in enumerate(row) if v==c}
            if len(base)>1:out.add(min(tuple(sorted((v+a)%n for v in base)) for a in range(n)))
    return sorted(out,key=lambda t:(-len(t),t))
def covered(S,pat,n):return [a for a in range(n) if all((v+a)%n in S for v in pat)]
def greedy(pats,n):
    rng=random.Random(136);profiles=[]
    for i in range(8):
        order=list(pats);rng.shuffle(order);order.sort(key=lambda p:-len(p));S={0}
        for pat in order:
            shift=min(range(n),key=lambda a:(len({(v+a)%n for v in pat}-S),a));S.update((v+shift)%n for v in pat)
        changed=True
        while changed:
            changed=False
            for v in sorted(S-{0}):
                smaller=S-{v}
                if all(covered(smaller,p,n) for p in pats):S=smaller;changed=True
        profiles.append(sorted(S))
    return min(profiles,key=lambda S:(len(S),S)),profiles
def build(pats,n,cap,warm=None):
    m=cp_model.CpModel();S=[m.NewBoolVar(f's_{r}') for r in range(n)];m.Add(S[0]==1);m.Add(sum(S)<=cap);choices=[]
    for i,pat in enumerate(pats):
        bits=[m.NewBoolVar(f'w_{i}_{a}') for a in range(n)];choices.append(bits);m.AddBoolOr(bits)
        for a,b in enumerate(bits):
            for v in pat:m.AddBoolOr([b.Not(),S[(v+a)%n]])
    m.Minimize(sum(S))
    if warm is not None and len(warm)<=cap:
        warm=set(warm)
        for r,s in enumerate(S):m.AddHint(s,int(r in warm))
        for pat,bits in zip(pats,choices):
            winner=covered(warm,pat,n)[0]
            for a,b in enumerate(bits):m.AddHint(b,int(a==winner))
    return m,S
def source(seed,lengths,k,n=83):
    r=random.Random(seed);q=list(range(n));r.shuffle(q);S=sorted(r.sample(range(n),k));b=[r.randrange(n) for _ in lengths];inv=[q.index(v) for v in range(n)];data=[];codes=[]
    for length,base in zip(lengths,b):
        row=[];plain=[]
        for t in range(length):
            options=[s for s in S if not row or inv[(s+base+t)%n]!=row[-1]];s=r.choice(options);plain.append(s);row.append(inv[(s+base+t)%n])
        data.append(row);codes.append(plain)
    g=q[0];h=b[0]
    return {'seed':seed,'panels':data,'codes':[[(v+h-g)%n for v in row] for row in codes],
            'key':{'q':[(v-g)%n for v in q],'beta':[(v-h)%n for v in b],'support':sorted((v+h-g)%n for v in S)}}
def preflight():
    rng=random.Random(136900);records=[];false_examples=[]
    for i in range(32):
        data=source(136900+i,[6,6],2,5)['panels'] if i<16 else [[rng.randrange(5) for _ in range(6)] for _ in range(2)]
        pats=patterns(data,5);masks=[{v for v in range(5) if mask>>v&1} for mask in range(32) if mask&1];valid=[S for S in masks if all(covered(S,p,5) for p in pats)];minimum=min(map(len,valid))
        warm,profiles=greedy(pats,5);m,S=build(pats,5,2,warm);solver=cp_model.CpSolver();solver.parameters.num_workers=1;solver.parameters.max_time_in_seconds=10;status=solver.StatusName(solver.Solve(m));assert status==('INFEASIBLE' if minimum>2 else 'OPTIMAL')
        if minimum<=2:assert solver.ObjectiveValue()==minimum
        for subset in valid:
            if len(subset)>2:continue
            has_full=False
            for shift in range(5):
                translated={(v+shift)%5 for v in subset}
                for tail in itertools.permutations(range(1,5)):
                    q=[0,*tail]
                    for base in range(5):
                        if all((q[c]-t-(base if j else 0))%5 in translated for j,row in enumerate(data) for t,c in enumerate(row)):has_full=True
            if not has_full:false_examples.append({'case':i,'support':sorted(subset)});break
        records.append({'data':data,'patterns':pats,'minimum':minimum,'status':status,'greedy_profiles':profiles})
    m,_=build([(0,1)],5,2);solver=cp_model.CpSolver();solver.parameters.max_time_in_seconds=0;assert solver.StatusName(solver.Solve(m))=='UNKNOWN'
    return {'cases':records,'projected_but_no_shift_completes':false_examples,'zero_limit':'UNKNOWN'}
def prepare():
    assert sha(ROOT/'data/corpus.json')=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus=json.loads((ROOT/'data/corpus.json').read_text());lengths=[len(corpus['full'][n]) for n in corpus['names']]
    for i,k in enumerate((26,37,26,37)):
        d=source(136001+i,lengths,k);dump(P/f'plant{i}.json',d);rename=list(range(83));random.Random(136100+i).shuffle(rename);q=[0]*83
        for c in range(83):q[rename[c]]=d['key']['q'][c]
        g=q[0];conj={'seed':136100+i,'panels':[[rename[c] for c in row] for row in d['panels']],
            'codes':[[(v-g)%83 for v in row] for row in d['codes']],
            'key':{'q':[(v-g)%83 for v in q],'beta':d['key']['beta'],'support':sorted((v-g)%83 for v in d['key']['support'])}}
        dump(P/f'conjugate{i}.json',conj)
    dump(P/'preflight.json',preflight());dump(P/'bindings.json',{'code_sha256':sha(__file__),'protocol_sha256':sha(P/'PROTOCOL.md'),'completion_sha256':sha(DEP),'preflight_sha256':sha(P/'preflight.json')});print('PREFLIGHT_PASS',flush=True)
def worker(label):
    d=json.loads((P/(label+'.json')).read_text());data=d['panels'];del d;train=[row[:2*len(row)//3] for row in data];pats=patterns(train,83);warm,profiles=greedy(pats,83);m,S=build(pats,83,37,warm)
    solver=cp_model.CpSolver();solver.parameters.num_workers=1;solver.parameters.random_seed=136;solver.parameters.max_time_in_seconds=60
    status=solver.StatusName(solver.Solve(m));subset=[r for r in range(83) if solver.Value(S[r])] if status in ('OPTIMAL','FEASIBLE') else None
    result={'label':label,'status':status,'support':subset,'patterns':[list(p) for p in pats],'greedy_profiles':profiles,'parameters':str(solver.parameters),'native_seconds':solver.WallTime(),'branches':solver.NumBranches(),'conflicts':solver.NumConflicts(),'best_bound':solver.BestObjectiveBound(),'model_sha256':hashlib.sha256(str(m.Proto()).encode()).hexdigest(),'runtime_sha256':sha(cp_model.__file__),'input_sha256':sha(P/(label+'.json'))}
    if subset is not None:result['inclusion_witnesses']=[covered(set(subset),p,83)[0] for p in pats]
    print(json.dumps(result),flush=True)
def run():
    bindings=json.loads((P/'bindings.json').read_text());assert bindings['code_sha256']==sha(__file__) and bindings['completion_sha256']==sha(DEP);results=[]
    for label in [f'plant{i}' for i in range(4)]+[f'conjugate{i}' for i in range(4)]:
        start=time.monotonic();p=subprocess.Popen([sys.executable,'-X','utf8','-B',__file__,'worker',label],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        try:out,err=p.communicate(timeout=120)
        except subprocess.TimeoutExpired:
            subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],capture_output=True);p.communicate(timeout=20);raise RuntimeError('Parent deadline '+label)
        assert p.returncode==0,(out,err);r=json.loads(out);r.update(parent_seconds=time.monotonic()-start,exit_code=p.returncode,stderr=err);dump(P/(label+'_projection.json'),r)
        print(label,'projection',r['status'],len(r['support']) if r['support'] is not None else None,flush=True)
        d=json.loads((P/(label+'.json')).read_text());train=[row[:2*len(row)//3] for row in d['panels']];finishes=[];keys=[]
        if r['support'] is not None:
            for shift in range(83):
                S={(v+shift)%83 for v in r['support']};got=conditional.solve(train,S,83,1000,100000)
                finishes.append({'shift':shift,'status':got['status'],'reason':got['reason'],'counts':got['counts'],'keys':got['keys']})
                keys.extend(got['keys'])
        chosen=min(keys,key=lambda k:(k['q'],k['beta'],k['support'])) if keys else None
        # Freeze selection above; only now compare truth/suffix or planted support size.
        correct=sum((chosen['q'][c]-chosen['beta'][j]-t)%83==d['codes'][j][t] for j,row in enumerate(d['panels']) for t,c in enumerate(row) if t>=2*len(row)//3) if chosen else None
        result={'projection':r,'completion':finishes,'selected_key':chosen,'suffix_correct':correct,'recovery_pass':chosen==d['key'] and correct==348,'planted_support_size':len(d['key']['support'])}
        results.append(result);dump(P/(label+'_result.json'),result);dump(P/'report.json',{'bindings':bindings,'results':results});print(label,'recovery',result['recovery_pass'],flush=True)
        if not result['recovery_pass']:break
if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare()
    elif sys.argv[1]=='worker':worker(sys.argv[2])
    else:run()
