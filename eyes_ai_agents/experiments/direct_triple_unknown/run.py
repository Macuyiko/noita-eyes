import importlib.util,itertools,json,math,random,re,threading,time
from pathlib import Path
from ortools.sat.python import cp_model
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
dep=ROOT/'experiments/direct_triple_charts/prototype.py';s=importlib.util.spec_from_file_location('codec',dep);P=importlib.util.module_from_spec(s);s.loader.exec_module(P)
import hashlib
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def trie(rows):
    children=[{}];parent=[None];paths={}
    for n,row in rows.items():
        node=0;path=[]
        for c in row:
            if c not in children[node]:children[node][c]=len(parent);parent.append([node,c]);children.append({})
            node=children[node][c];path.append(node)
        paths[n]=path
    return children,parent,paths
def build(rows,n=9,k=3,cap=41):
    triples=list(itertools.combinations(range(n),k));masks=[sum(1<<a for a in t)for t in triples];L=len(triples);pairs=list(itertools.combinations(range(n),2))
    m=cp_model.CpModel();B=[[m.new_bool_var(f'b_{c}_{a}')for a in range(n)]for c in range(L)]
    M=[m.new_int_var_from_domain(cp_model.Domain.from_values(masks),f'm_{c}')for c in range(L)]
    for c in range(L):m.add(sum(B[c])==k);m.add(M[c]==sum((1<<a)*B[c][a]for a in range(n)))
    m.add_all_different(M)
    for a in range(n):m.add(sum(B[c][a]for c in range(L))==math.comb(n-1,k-1))
    D=[]
    for c in range(L):
        row=[]
        for a,b in pairs:
            d=m.new_bool_var(f'd_{c}_{a}_{b}');m.add(B[c][a]!=B[c][b]).only_enforce_if(d);m.add(B[c][a]==B[c][b]).only_enforce_if(d.Not());row.append(d)
        D.append(row)
    children,parent,paths=trie(rows);O=[[1]*len(pairs)];ranks={0:list(range(n))};used=[m.new_bool_var(f'used_{i}')for i in range(L-1)];m.add(sum(used)<=cap)
    pairindex={p:i for i,p in enumerate(pairs)}
    for node in range(1,len(parent)):O.append([m.new_bool_var(f'o_{node}_{a}_{b}')for a,b in pairs])
    for node in range(1,len(parent)):
        v,c=parent[node]
        if v not in ranks:
            ranks[v]=[m.new_int_var(0,n-1,f'r_{v}_{a}')for a in range(n)]
            for a in range(n):m.add(ranks[v][a]==sum(O[v][pairindex[b,a]]for b in range(a))+sum(1-O[v][pairindex[a,b]]for b in range(a+1,n)))
        U=[m.new_bool_var(f'u_{node}_{r}')for r in range(n)];m.add(sum(U)==k)
        for a in range(n):m.add_element(ranks[v][a],U,B[c][a])
        code=m.new_int_var_from_domain(cp_model.Domain.from_values(masks[1:]),f'h_{node}');index=m.new_int_var(0,L-2,f'j_{node}')
        m.add(code==sum((1<<r)*U[r]for r in range(n)));m.add_allowed_assignments([code,index],[[v,i]for i,v in enumerate(masks[1:])]);m.add_element(index,used,1)
        for pi,(a,b)in enumerate(pairs):
            m.add(O[node][pi]==B[c][a]).only_enforce_if(D[c][pi]);m.add(O[node][pi]==O[v][pi]).only_enforce_if(D[c][pi].Not())
    assert m.validate()==''
    meta=dict(n=n,k=k,cap=cap,rows=rows,parent=parent,paths=paths,masks=masks,mask_indices=[v.index for v in M])
    return m,M,meta
def literal(rows,key,n=9,k=3):
    triples=list(itertools.combinations(range(n),k));out={}
    for name,row in rows.items():
        head=list(range(n));word=[]
        for c in row:
            positions=tuple(i for i,a in enumerate(head)if a in key[c])
            if positions==triples[0]:return None
            word.append(triples.index(positions)-1);head=[head[i]for i in positions]+[a for i,a in enumerate(head)if i not in positions]
        out[name]=word
    return out
def tiny():
    triples=list(itertools.combinations(range(4),2));rng=random.Random(820999);fixtures=[]
    for i in range(2):
        key=rng.sample(triples,6);rows={}
        for name in ['a','b']:
            head=list(range(4));ct=[]
            for _ in range(4):
                pos=rng.choice(triples[1:]);ct.append(key.index(tuple(sorted(head[j]for j in pos))));head=[head[j]for j in pos]+[a for j,a in enumerate(head)if j not in pos]
            rows[name]=ct
        fixtures.append(rows)
    fixtures.append({'a':[0,0]});records=[]
    for rows in fixtures:
        truth=set()
        for key in itertools.permutations(triples):
            word=literal(rows,key,4,2)
            if word is not None and len({x for w in word.values()for x in w})<=3:truth.add(tuple(sum(1<<a for a in t)for t in key))
        model,mask,meta=build(rows,4,2,3);found=set()
        class Observer(cp_model.CpSolverSolutionCallback):
            def on_solution_callback(self):found.add(tuple(self.value(v)for v in mask))
        solver=cp_model.CpSolver();solver.parameters.enumerate_all_solutions=True;solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=10
        status=solver.solve(model,Observer());assert status in [cp_model.OPTIMAL,cp_model.INFEASIBLE]and truth==found
        records.append(dict(rows=rows,keys=sorted(map(list,found)),status=solver.status_name(status)))
    (HERE/'tiny.json').write_text(json.dumps(records,indent=2)+'\n');print('TINY',list(map(lambda r:len(r['keys']),records)),flush=True)
def fit(name,rows,knownkey=None):
    begin=time.monotonic();model,mask,meta=build(rows);model.export_to_file(str(HERE/(name+'_model.txt')))
    (HERE/(name+'_meta.json')).write_text(json.dumps(meta,indent=2)+'\n');modelhash=sha(HERE/(name+'_model.txt'));build_seconds=time.monotonic()-begin
    calls=[]
    for pinned in ([True,False]if knownkey is not None else[False]):
        current=model.clone()if pinned else model
        if pinned:
            for v,t in zip(mask,knownkey):current.add(current.get_int_var_from_proto_index(v.index)==sum(1<<a for a in t))
        solver=cp_model.CpSolver();solver.parameters.num_search_workers=16;solver.parameters.max_time_in_seconds=15 if pinned else 120;solver.parameters.random_seed=820
        solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False;tag=name+('_known'if pinned else'_unknown');lines=[];lock=threading.Lock()
        with (HERE/(tag+'.log')).open('w',encoding='utf-8')as log:
            def callback(line):
                with lock:log.write(line);log.flush();lines.append(line)
                if 'Starting search at' in line:print(tag,line.strip(),flush=True)
            solver.log_callback=callback;start=time.monotonic();status=solver.solve(current);elapsed=time.monotonic()-start
        result=dict(pinned=pinned,status=solver.status_name(status),native_seconds=elapsed,workers=16,budget=15 if pinned else 120,
            branches=solver.num_branches,conflicts=solver.num_conflicts,response_stats=solver.response_stats(),search_start=[line.strip()for line in lines if 'Starting search at'in line],log_sha256=sha(HERE/(tag+'.log')))
        if status in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
            values=[solver.value(v)for v in mask];key=[[a for a in range(9)if value>>a&1]for value in values];word=literal(rows,key);assert word is not None and len({x for w in word.values()for x in w})<=41
            result.update(key=key,key_sha256=digest(key),decoded=word)
        calls.append(result);print(tag,result['status'],'seconds',round(elapsed,3),'branches',result['branches'],flush=True)
        if pinned and status not in [cp_model.OPTIMAL,cp_model.FEASIBLE]:break
    assert sha(HERE/(name+'_model.txt'))==modelhash
    rec=dict(name=name,build_seconds=build_seconds,model_sha256=modelhash,meta_sha256=sha(HERE/(name+'_meta.json')),variables=len(model.proto.variables),constraints=len(model.proto.constraints),calls=calls)
    (HERE/(name+'.json')).write_text(json.dumps(rec,indent=2)+'\n');return rec
def source(full,seed,external):
    rng=random.Random(seed);key=rng.sample(P.TRIPLES,84);alphabet=rng.sample(range(83),37);inputs={};rows={}
    for n,row in full.items():
        word=[rng.choice(alphabet)for _ in row[int(external):]];ct,_=P.encrypt(word,key);inputs[n]=word;rows[n]=ct
    cuts={n:4*len(r)//5 for n,r in rows.items()}
    coverage=[len({c for r in rows.values()for c in r}),len({c for n,r in rows.items()for c in r[:cuts[n]]}),len({h for n,w in inputs.items()for h in w[:cuts[n]]})]
    assert coverage[0]==84 and coverage[1]>=82 and coverage[2]==37
    return dict(seed=seed,external=external,key=key,key_sha256=digest(key),alphabet=alphabet,inputs=inputs,rows=rows,cuts=cuts,coverage=coverage)
def recovery(src,rec):
    call=rec['calls'][-1]
    if call['pinned']or'key'not in call:return dict(passed=False,reason='no unknown key')
    rename={};reverse={}
    for n,word in call['decoded'].items():
        for p,q in zip(src['inputs'][n],word):
            if rename.get(p,q)!=q or reverse.get(q,p)!=p:return dict(passed=False,reason='training input pattern not identified')
            rename[p]=q;reverse[q]=p
    predictions={};key=list(map(tuple,call['key']))
    for n,word in src['inputs'].items():
        cut=src['cuts'][n];train=src['rows'][n][:cut];_,state=P.decrypt(train,key);predictions[n]=P.encrypt([rename[p]for p in word[cut:]],key,state)[0]
    truth={n:r[src['cuts'][n]:]for n,r in src['rows'].items()}
    return dict(passed=predictions==truth,rename=rename,rename_sha256=digest(rename),predictions=predictions,cells=210)
def main():
    begin=time.monotonic();tiny();corpus=ROOT/'data/corpus.json';full=json.loads(corpus.read_bytes())['full'];assert sum(map(len,full.values()))==1036
    sources=[source(full,820000+i,not bool(i))for i in range(2)];(HERE/'sources.json').write_text(json.dumps(sources,indent=2)+'\n');fits=[];gate=True
    for i,src in enumerate(sources):
        train={n:r[:src['cuts'][n]]for n,r in src['rows'].items()};rec=fit(f'source{i}',train,src['key']);forecast=recovery(src,rec);fits.append(dict(fit=rec,recovery=forecast))
        if not forecast['passed']:gate=False;break
    actual={}
    if gate:
        for external in [True,False]:
            rows={n:r[int(external):]for n,r in full.items()};train={n:r[:4*len(r)//5]for n,r in rows.items()};actual[f'raw{int(external)}']=fit(f'actual_raw{int(external)}',train)
    paths=[corpus,HERE/'PLAN.md',HERE/'run.py',HERE/'tiny.json',HERE/'sources.json',dep]
    result=dict(gate=gate,sources=fits,actual=actual,seconds=time.monotonic()-begin,hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p)for p in paths})
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n');print('DONE',gate,round(result['seconds'],3),flush=True)
if __name__=='__main__':main()
