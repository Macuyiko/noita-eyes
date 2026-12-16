import hashlib,itertools,json,math,random,subprocess,sys,time
from pathlib import Path
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):Path(p).write_text(json.dumps(x,indent=2)+'\n',encoding='utf8')
def build(data,n,cap):
    m=cp_model.CpModel(); X=[[m.NewBoolVar(f'x_{c}_{v}') for v in range(n)] for c in range(n)]
    for row in X:m.AddExactlyOne(row)
    for v in range(n):m.AddExactlyOne([X[c][v] for c in range(n)])
    m.Add(X[0][0]==1)
    S=[m.NewBoolVar(f's_{r}') for r in range(n)];m.Add(sum(S)<=cap)
    bits=[];rotations=[];nb=(n-1).bit_length()
    for j,panel in enumerate(data):
        if j==0:bits.append([]);rotations.append(S);continue
        b=[m.NewBoolVar(f'b_{j}_{k}') for k in range(nb)];bits.append(b)
        m.Add(sum((1<<k)*b[k] for k in range(nb))<=n-1);prev=S
        for k in range(nb):
            cur=[m.NewBoolVar(f'z_{j}_{k}_{r}') for r in range(n)]
            for r,y in enumerate(cur):
                a=prev[(r-(1<<k))%n];d=prev[r]
                for clause in ([b[k].Not(),y.Not(),a],[b[k].Not(),y,a.Not()],
                               [b[k],y.Not(),d],[b[k],y,d.Not()]):m.AddBoolOr(clause)
            prev=cur
        rotations.append(prev)
    for j,panel in enumerate(data):
        for c,t in sorted(set((c,t%n) for t,c in enumerate(panel))):
            for v in range(n):m.AddBoolOr([X[c][v].Not(),rotations[j][(v-t)%n]])
    m.Minimize(sum(S));return m,X,S,bits

def assignment(m,key,n):
    out=[]
    for var in m.Proto().variables:
        parts=var.name.split('_');kind=parts[0];a=list(map(int,parts[1:]))
        if kind=='x':value=int(key['q'][a[0]]==a[1])
        elif kind=='s':value=int(a[0] in key['support'])
        elif kind=='b':value=(key['beta'][a[0]]>>a[1])&1
        else:
            j,k,r=a;partial=key['beta'][j]&((1<<(k+1))-1)
            value=int((r-partial)%n in key['support'])
        out.append(value)
    return out

def check_proto(m,values):
    p=m.Proto();count=0
    for v,x in zip(p.variables,values):
        assert any(v.domain[k]<=x<=v.domain[k+1] for k in range(0,len(v.domain),2))
    def lit(v):return values[v] if v>=0 else 1-values[-v-1]
    for c in p.constraints:
        assert not list(c.enforcement_literal)
        if c.has_bool_or():assert any(lit(v) for v in c.bool_or.literals)
        elif c.has_exactly_one():assert sum(lit(v) for v in c.exactly_one.literals)==1
        elif c.has_linear():
            z=sum(values[v]*a for v,a in zip(c.linear.vars,c.linear.coeffs));d=c.linear.domain
            assert any(d[k]<=z<=d[k+1] for k in range(0,len(d),2))
        else:raise AssertionError(str(c))
        count+=1
    return count

def generate(seed,lengths,k,n=83):
    rng=random.Random(seed);q=list(range(n));rng.shuffle(q);S=sorted(rng.sample(range(n),k));beta=[rng.randrange(n) for _ in lengths]
    inv=[q.index(v) for v in range(n)];panels=[];codes=[]
    for length,b in zip(lengths,beta):
        panel=[];plain=[]
        for t in range(length):
            options=[s for s in S if not panel or inv[(s+b+t)%n]!=panel[-1]]
            s=rng.choice(options);plain.append(s);panel.append(inv[(s+b+t)%n])
        panels.append(panel);codes.append(plain)
    g=q[0];h=beta[0]
    key={'q':[(v-g)%n for v in q],'beta':[(v-h)%n for v in beta],
         'support':sorted((v+h-g)%n for v in S)}
    codes=[[(v+h-g)%n for v in row] for row in codes]
    return {'seed':seed,'n':n,'panels':panels,'key':key,'codes':codes}

def preflight():
    # Exhaustive independent minimum over all gauged keys and all base values.
    rng=random.Random(134900);cases=[]
    for i in range(16):
        data=generate(134900+i,[6,6],2,5)['panels'] if i<8 else [[rng.randrange(5) for _ in range(6)] for _ in range(2)]
        best=5
        for tail in itertools.permutations(range(1,5)):
            q=(0,)+tail
            for b in range(5):
                S={(q[c]-t)%5 for t,c in enumerate(data[0])}|{(q[c]-t-b)%5 for t,c in enumerate(data[1])}
                best=min(best,len(S))
        m,X,S,bits=build(data,5,2);solver=cp_model.CpSolver();solver.parameters.num_workers=1;solver.parameters.max_time_in_seconds=10
        status=solver.Solve(m);name=solver.StatusName(status)
        assert (name=='INFEASIBLE')==(best>2)
        if best<=2:assert name=='OPTIMAL' and round(solver.ObjectiveValue())==best
        cases.append({'minimum':best,'status':name})
    # Every rotation/base and every one-hot support, including high rotation bit.
    rotations=0
    for n in (5,83):
        for base in range(n):
            for point in range(n):
                v=[int(r==point) for r in range(n)]
                for k in range((n-1).bit_length()):
                    if (base>>k)&1:v=[v[(r-(1<<k))%n] for r in range(n)]
                assert v==[int((r-base)%n==point) for r in range(n)];rotations+=1
    m,*_=build([[0,1],[2,3]],5,2);solver=cp_model.CpSolver();solver.parameters.max_time_in_seconds=0
    assert solver.StatusName(solver.Solve(m))=='UNKNOWN'
    return {'tiny':cases,'rotation_cases':rotations,'zero_limit':'UNKNOWN'}

def prepare():
    assert sha(ROOT/'data/corpus.json')=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus=json.loads((ROOT/'data/corpus.json').read_text());lengths=[len(corpus['full'][name]) for name in corpus['names']]
    pf=preflight();given=[]
    for i,k in enumerate((26,37,26,37)):
        obj=generate(134001+i,lengths,k);dump(HERE/f'plant{i}.json',obj)
        rename=list(range(83));random.Random(134100+i).shuffle(rename)
        # raw c becomes rename[c]; normalize q again, retaining beta0=0.
        q=[0]*83
        for c in range(83):q[rename[c]]=obj['key']['q'][c]
        g=q[0];conj={'seed':134100+i,'n':83,'panels':[[rename[c] for c in row] for row in obj['panels']],
          'key':{'q':[(v-g)%83 for v in q],'beta':obj['key']['beta'],'support':sorted((v-g)%83 for v in obj['key']['support'])},
          'codes':[[(v-g)%83 for v in row] for row in obj['codes']]}
        dump(HERE/f'conjugate{i}.json',conj)
        for label,dataset in ((f'plant{i}',obj),(f'conjugate{i}',conj)):
            train=[row[:2*len(row)//3] for row in dataset['panels']];m,*_=build(train,83,37)
            count=check_proto(m,assignment(m,dataset['key'],83))
            assert all(dataset['codes'][j][t]==(dataset['key']['q'][c]-dataset['key']['beta'][j]-t)%83 for j,row in enumerate(dataset['panels']) for t,c in enumerate(row))
            given.append({'label':label,'sha256':sha(HERE/(label+'.json')),'variables':len(m.Proto().variables),'constraints':count,'model_sha256':hashlib.sha256(str(m.Proto()).encode()).hexdigest()})
    dump(HERE/'preflight.json',{'code_sha256':sha(__file__),'protocol_sha256':sha(HERE/'PROTOCOL.md'),'preflight':pf,'supplied_key_audits':given})
    print('PREFLIGHT_PASS',flush=True)

def worker(label):
    # Source truth is not loaded into the builder or solver; only panels are passed.
    dataset=json.loads((HERE/(label+'.json')).read_text());data=dataset['panels'];del dataset
    train=[row[:2*len(row)//3] for row in data];start=time.monotonic();m,X,S,bits=build(train,83,37)
    solver=cp_model.CpSolver();solver.parameters.num_workers=1;solver.parameters.random_seed=134;solver.parameters.max_time_in_seconds=180
    built=time.monotonic();status=solver.Solve(m);end=time.monotonic();name=solver.StatusName(status)
    out={'label':label,'input_sha256':sha(HERE/(label+'.json')),'code_sha256':sha(__file__),'runtime_sha256':sha(cp_model.__file__),
         'model_sha256':hashlib.sha256(str(m.Proto()).encode()).hexdigest(),'parameters':str(solver.parameters),
         'status':name,'build_seconds':built-start,'native_wall_seconds':solver.WallTime(),'elapsed_seconds':end-start,
         'branches':solver.NumBranches(),'conflicts':solver.NumConflicts(),'best_bound':solver.BestObjectiveBound(),'key':None}
    if name in ('OPTIMAL','FEASIBLE'):
        key={'q':[next(v for v in range(83) if solver.Value(X[c][v])) for c in range(83)],
             'support':[r for r in range(83) if solver.Value(S[r])],
             'beta':[sum((1<<k)*solver.Value(b) for k,b in enumerate(row)) for row in bits]}
        out['key']=key;out['objective']=solver.ObjectiveValue()
        out['serialized_witness_constraints']=check_proto(m,[solver.Value(v) for v in [m.GetBoolVarFromProtoIndex(i) for i in range(len(m.Proto().variables))]])
    print(json.dumps(out),flush=True)

def run():
    assert json.loads((HERE/'preflight.json').read_text())['code_sha256']==sha(__file__)
    results=[]
    for label in [f'plant{i}' for i in range(4)]+[f'conjugate{i}' for i in range(4)]:
        start=time.monotonic();p=subprocess.Popen([sys.executable,'-X','utf8','-B',__file__,'worker',label],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        try:out,err=p.communicate(timeout=240)
        except subprocess.TimeoutExpired:
            subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],capture_output=True);out,err=p.communicate(timeout=20)
            raise RuntimeError('Parent deadline; retained no result: '+label)
        assert p.returncode==0,(out,err)
        r=json.loads(out);r['parent_seconds']=time.monotonic()-start;r['exit_code']=p.returncode;r['stderr']=err
        d=json.loads((HERE/(label+'.json')).read_text());key=r['key']
        suffix=[(j,t,c) for j,row in enumerate(d['panels']) for t,c in enumerate(row) if t>=2*len(row)//3]
        r['suffix_correct']=sum((key['q'][c]-key['beta'][j]-t)%83==d['codes'][j][t] for j,t,c in suffix) if key else None
        r['recovery_pass']=key==d['key'] and r['suffix_correct']==348
        dump(HERE/(label+'_result.json'),r);results.append(r)
        dump(HERE/'run.json',{'results':results,'gate_pass':all(x['recovery_pass'] for x in results),'code_sha256':sha(__file__)})
        print(label,r['status'],'recovery',r['recovery_pass'],flush=True)
        if not r['recovery_pass']:break

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='prepare':prepare()
    elif mode=='worker':worker(sys.argv[2])
    else:run()
