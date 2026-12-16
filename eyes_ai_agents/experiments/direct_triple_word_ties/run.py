import hashlib,importlib.util,itertools,json,random,threading,time
from pathlib import Path
from ortools.sat.python import cp_model
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
dep=ROOT/'experiments/direct_triple_unknown/run.py';s=importlib.util.spec_from_file_location('base',dep);base=importlib.util.module_from_spec(s);s.loader.exec_module(base)
P,sha,digest=base.P,base.sha,base.digest
WINDOWS=[('H1','E2',40,71,'E2',75),('H3','E4',69,102,'W4',72),('H5','W1',30,57,'E2',35),('S','E1',34,50,'W1',34)]
def append_ties(model,meta,ties):
    byname={v.name:i for i,v in enumerate(model.proto.variables)};added=[]
    for a,i,b,j,label in ties:
        x,y=meta['paths'][a][i],meta['paths'][b][j]
        model.add(model.get_int_var_from_proto_index(byname[f'j_{x}'])==model.get_int_var_from_proto_index(byname[f'j_{y}']))
        added.append(dict(a=a,i=i,b=b,j=j,label=label,nodes=[x,y]))
    meta['ties']=added;assert model.validate()==''
def training_ties(train,external):
    out=[]
    for label,a,s,e,b,t in WINDOWS:
        for k in range(e-s):
            i,j=s+k-int(external),t+k-int(external)
            if 0<=i<len(train[a])and 0<=j<len(train[b]):out.append((a,i,b,j,label))
    return out
def source(full,seed,external):
    rng=random.Random(seed);payload={n:r[int(external):]for n,r in full.items()};children,parent,paths=base.trie(payload);root=list(range(len(parent)))
    def find(x):
        while root[x]!=x:root[x]=root[root[x]];x=root[x]
        return x
    for label,a,s,e,b,t in WINDOWS:
        for k in range(e-s):root[find(paths[b][t+k-int(external)])]=find(paths[a][s+k-int(external)])
    classes={find(x)for x in range(1,len(parent))};adj={x:set()for x in classes}
    for family in children:
        for a,b in itertools.combinations(family.values(),2):
            x,y=find(a),find(b);assert x!=y,'word policy merges distinct sibling inputs';adj[x].add(y);adj[y].add(x)
    key=rng.sample(P.TRIPLES,84);alphabet=rng.sample(range(83),37);colours={}
    for x in sorted(classes,key=lambda x:(-len(adj[x]),x)):
        options=[h for h in alphabet if h not in {colours[y]for y in adj[x]if y in colours}];assert options;colours[x]=rng.choice(options)
    inputs={n:[colours[find(v)]for v in path]for n,path in paths.items()};rows={n:P.encrypt(w,key)[0]for n,w in inputs.items()}
    assert base.trie(rows)[2]==paths;cuts={n:4*len(r)//5 for n,r in rows.items()}
    coverage=[len({c for r in rows.values()for c in r}),len({c for n,r in rows.items()for c in r[:cuts[n]]}),len({h for n,w in inputs.items()for h in w[:cuts[n]]})]
    assert coverage[0]==84 and coverage[1]>=82 and coverage[2]==37
    return dict(seed=seed,external=external,key=key,key_sha256=digest(key),alphabet=alphabet,inputs=inputs,rows=rows,cuts=cuts,coverage=coverage,
        target_prefix_paths=paths,input_classes=[find(x)for x in range(len(parent))],class_colours=colours,graph=dict(classes=len(classes),edges=sum(map(len,adj.values()))//2,max_degree=max(map(len,adj.values()))))
def tiny():
    rng=random.Random(821999);triples=list(itertools.combinations(range(4),2));records=[]
    for case in range(3):
        if case<2:
            key=rng.sample(triples,6);abc=rng.sample(range(5),3);words={'a':[abc[0],abc[1],abc[2],abc[0]],'b':[abc[0],abc[2],abc[1],abc[0]]};rows={}
            for n,w in words.items():
                head=list(range(4));ct=[]
                for h in w:
                    pos=triples[h+1];ct.append(key.index(tuple(sorted(head[i]for i in pos))));head=[head[i]for i in pos]+[a for i,a in enumerate(head)if i not in pos]
                rows[n]=ct
            ties=[('a',0,'b',0,'t'),('a',3,'b',3,'t'),('a',0,'a',3,'t')]
        else:rows={'a':[0,0]};ties=[]
        truth=set()
        for key in itertools.permutations(triples):
            word=base.literal(rows,key,4,2)
            if word is not None and len({h for w in word.values()for h in w})<=3 and all(word[a][i]==word[b][j]for a,i,b,j,label in ties):truth.add(tuple(sum(1<<a for a in t)for t in key))
        m,mask,meta=base.build(rows,4,2,3);append_ties(m,meta,ties);found=set()
        class Observer(cp_model.CpSolverSolutionCallback):
            def on_solution_callback(self):found.add(tuple(self.value(v)for v in mask))
        solver=cp_model.CpSolver();solver.parameters.enumerate_all_solutions=True;solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=10;status=solver.solve(m,Observer())
        assert status in [cp_model.OPTIMAL,cp_model.INFEASIBLE]and truth==found;records.append(dict(rows=rows,ties=ties,keys=sorted(map(list,found)),status=solver.status_name(status)))
    (HERE/'tiny.json').write_text(json.dumps(records,indent=2)+'\n');print('TINY',[len(r['keys'])for r in records],flush=True)
def fit(name,train,external,knownkey=None):
    start=time.monotonic();m,mask,meta=base.build(train);append_ties(m,meta,training_ties(train,external));m.export_to_file(str(HERE/(name+'_model.txt')))
    meta['external']=external;meta['windows']=WINDOWS;(HERE/(name+'_meta.json')).write_text(json.dumps(meta,indent=2)+'\n');build_seconds=time.monotonic()-start;calls=[]
    for pinned in ([True,False]if knownkey is not None else[False]):
        model=m.clone()if pinned else m
        if pinned:
            for v,t in zip(mask,knownkey):model.add(model.get_int_var_from_proto_index(v.index)==sum(1<<a for a in t))
        solver=cp_model.CpSolver();solver.parameters.num_search_workers=16;solver.parameters.max_time_in_seconds=15 if pinned else 120;solver.parameters.random_seed=821
        solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False;tag=name+('_known'if pinned else'_unknown');lines=[];lock=threading.Lock()
        with (HERE/(tag+'.log')).open('w',encoding='utf-8')as log:
            def callback(line):
                with lock:log.write(line);log.flush();lines.append(line)
                if 'Starting search at'in line:print(tag,line.strip(),flush=True)
            solver.log_callback=callback;begin=time.monotonic();status=solver.solve(model);elapsed=time.monotonic()-begin
        r=dict(pinned=pinned,status=solver.status_name(status),native_seconds=elapsed,workers=16,budget=15 if pinned else 120,branches=solver.num_branches,
            conflicts=solver.num_conflicts,response_stats=solver.response_stats(),search_start=[line.strip()for line in lines if 'Starting search at'in line],log_sha256=sha(HERE/(tag+'.log')))
        if status in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
            key=[[a for a in range(9)if solver.value(v)>>a&1]for v in mask];decoded=base.literal(train,key);assert decoded is not None and len({h for w in decoded.values()for h in w})<=41
            assert all(decoded[t['a']][t['i']]==decoded[t['b']][t['j']]for t in meta['ties']);r.update(key=key,key_sha256=digest(key),decoded=decoded)
        calls.append(r);print(tag,r['status'],round(elapsed,3),'branches',r['branches'],flush=True)
        if pinned and status not in [cp_model.OPTIMAL,cp_model.FEASIBLE]:break
    result=dict(name=name,build_seconds=build_seconds,model_sha256=sha(HERE/(name+'_model.txt')),meta_sha256=sha(HERE/(name+'_meta.json')),
        variables=len(m.proto.variables),constraints=len(m.proto.constraints),ties=len(meta['ties']),calls=calls)
    (HERE/(name+'.json')).write_text(json.dumps(result,indent=2)+'\n');return result
def main():
    begin=time.monotonic();tiny();corpus=ROOT/'data/corpus.json';full=json.loads(corpus.read_bytes())['full'];assert sum(map(len,full.values()))==1036
    sources=[source(full,821000+i,not bool(i))for i in range(2)];(HERE/'sources.json').write_text(json.dumps(sources,indent=2)+'\n');fits=[];gate=True
    for i,src in enumerate(sources):
        train={n:r[:src['cuts'][n]]for n,r in src['rows'].items()};f=fit(f'source{i}',train,src['external'],src['key']);forecast=base.recovery(src,f);fits.append(dict(fit=f,recovery=forecast))
        if not forecast['passed']:gate=False;break
    actual={}
    if gate:
        for external in [True,False]:
            rows={n:r[int(external):]for n,r in full.items()};train={n:r[:4*len(r)//5]for n,r in rows.items()};f=fit(f'actual_raw{int(external)}',train,external)
            call=f['calls'][-1]
            if 'key'in call:
                key=list(map(tuple,call['key']));_,states=base.literal(train,key),None;used={h for w in call['decoded'].values()for h in w};reserve={}
                for n,row in rows.items():
                    cut=len(train[n]);_,state=P.decrypt(row[:cut],key);word,_=P.decrypt(row[cut:],key,state);reserve[n]=sum(h not in used for h in word)
                f['frozen_reserve_new_head_occurrences']=reserve
            actual[f'raw{int(external)}']=f
    paths=[corpus,HERE/'PLAN.md',HERE/'run.py',HERE/'tiny.json',HERE/'sources.json',dep,ROOT/'experiments/direct_triple_charts/prototype.py']
    result=dict(gate=gate,sources=fits,actual=actual,seconds=time.monotonic()-begin,hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p)for p in paths})
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n');print('DONE',gate,round(result['seconds'],3),flush=True)
if __name__=='__main__':main()
