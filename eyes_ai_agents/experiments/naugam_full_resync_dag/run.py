import hashlib
import importlib.util
import itertools
import json
import random
import subprocess
import sys
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
spec=importlib.util.spec_from_file_location('local_reset_formula',ROOT/'experiments/naugam_resync_pairing/run.py')
F=importlib.util.module_from_spec(spec); spec.loader.exec_module(F)
P,D,S,K=83,33,8,41
def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,x): (HERE/name).write_text(json.dumps(x,indent=2)+'\n')

def graph(rows):
    nodes=[dict(depth=0,out=[])]; edges=[]; blocks=[]; cache={}; paths=[]
    def edge(v,kind,label=None):
        key=(v,kind,label)
        if key not in cache:
            w=len(nodes); nodes.append(dict(depth=nodes[v]['depth']+(4 if kind=='reset' else 1),out=[]))
            e=len(edges); edges.append(dict(parent=v,child=w,kind=kind,label=label,blocks=[])); nodes[v]['out'].append(e); cache[key]=e
        return cache[key]
    for panel,row in enumerate(rows):
        v=0; path=[]; j=0
        while j<len(row):
            if panel in [0,1] and j in [24,32]:
                ct=row[j:j+4]; assert len(ct)==len(set(ct))==4
                e=edge(v,'reset'); b=len(blocks)
                blocks.append(dict(edge=e,outputs=ct,panel=panel,payload_start=j))
                edges[e]['blocks'].append(b); path.extend([['m',b,t] for t in range(4)]); j+=4
            else:
                e=edge(v,'step',row[j]); path.append(['s',e]); j+=1
            v=edges[e]['child']
        paths.append(path)
    order=sorted(range(len(nodes)),key=lambda v:nodes[v]['depth'])
    live=[set() for _ in nodes]
    for v in reversed(order):
        for e in nodes[v]['out']:
            data=edges[e]; live[v]|=live[data['child']]
            if data['kind']=='step': live[v].add(data['label'])
            else:
                for b in data['blocks']: live[v].update(blocks[b]['outputs'])
    assert len(blocks)==4 and sum(e['kind']=='reset' for e in edges)==2
    return dict(nodes=nodes,edges=edges,blocks=blocks,paths=paths,order=order,live=[sorted(x) for x in live])

def shape(g):
    return [(n['depth'],[(g['edges'][e]['kind'],g['edges'][e]['child']) for e in n['out']]) for n in g['nodes']]

def synthetic(rows,seed):
    g=graph(rows); rng=random.Random(seed); key=rng.sample(range(83),83)
    decks={0:key}; outputs={}; heads={}; macro_out={}; macro_heads={}
    words=[w for w in F.B.library() if len(set(F.B.emit(list(range(83)),w)[0]))==4]
    assert len(words)==2208
    def setdeck(v,deck):
        if v in decks: assert decks[v]==deck
        else: decks[v]=deck
    for v in g['order']:
        if not g['nodes'][v]['out']: continue
        deck=decks[v]; chosen={}
        for e in g['nodes'][v]['out']:
            data=g['edges'][e]
            if data['kind']!='reset': continue
            for b in data['blocks']:
                label=g['blocks'][b]['outputs'][0]; assert label not in chosen
                choices=[w for w in words if w[0] not in chosen.values()]
                hh=rng.choice(choices); chosen[label]=hh[0]
                ct,after=F.B.emit(deck,hh)
                macro_out[b]=ct; macro_heads[b]=list(hh); setdeck(data['child'],after)
        for e in g['nodes'][v]['out']:
            data=g['edges'][e]
            if data['kind']!='step': continue
            c=data['label']
            if c not in chosen: chosen[c]=rng.choice([h for h in range(41) if h not in chosen.values()])
            h=chosen[c]; ct,after=F.B.emit(deck,[h]); heads[e]=h; outputs[e]=ct[0]; setdeck(data['child'],after)
    generated=[]; inputs=[]
    for path in g['paths']:
        ct=[]; hh=[]
        for ref in path:
            if ref[0]=='s': ct.append(outputs[ref[1]]); hh.append(heads[ref[1]])
            else: ct.append(macro_out[ref[1]][ref[2]]); hh.append(macro_heads[ref[1]][ref[2]])
        generated.append(ct); inputs.append(hh)
    assert shape(graph(generated))==shape(g)
    assert len({c for row in generated for c in row})==83
    src=dict(seed=seed,key=key,inputs=inputs,rows=generated,key_hash=digest(key),rows_hash=digest(generated),inputs_hash=digest(inputs))
    replay(generated,key,inputs)
    return src

def replay(rows,key,inputs):
    assert sorted(key)==list(range(83)) and len(rows)==len(inputs)==9
    traces=[]
    for row,hh in zip(rows,inputs):
        assert len(row)==len(hh)
        deck=key[:]; history=[deck]
        for c,h in zip(row,hh):
            assert h<41 and deck[h]==c
            _,deck=F.B.emit(deck,[h]); history.append(deck)
        traces.append(history)
    for panel in [0,1]:
        for a in [24,32]: assert traces[panel][a+4]==[traces[panel][a][(i-32)%83] for i in range(83)]
    for t in [24,28,32,36]: assert traces[0][t]==traces[1][t]
    return True

def model(rows):
    from ortools.sat.python import cp_model
    g=graph(rows); m=cp_model.CpModel()
    pos=[{c:m.new_int_var(0,82,f'x_{v}_{c}') for c in ls} for v,ls in enumerate(g['live'])]
    m.add_all_different(list(pos[0].values())); edgehead={}; blockheads={}
    def plus(x,amount,name):
        y=m.new_int_var(0,82,name); m.add_modulo_equality(y,x+amount,83); return y
    for e,data in enumerate(g['edges']):
        v,w=data['parent'],data['child']; state=pos[v]
        if data['kind']=='step':
            eye=data['label']; h=state[eye]; edgehead[e]=h; m.add(h<41)
            partner=plus(h,33,f'partner_{e}')
            for c,y in pos[w].items():
                x=state[c]
                if c==eye: base=partner
                else:
                    q=m.new_bool_var(f'touch_{e}_{c}')
                    m.add(x==partner).only_enforce_if(q); m.add(x!=partner).only_enforce_if(q.Not())
                    base=m.new_int_var(0,82,f'base_{e}_{c}')
                    m.add(base==h).only_enforce_if(q); m.add(base==x).only_enforce_if(q.Not())
                m.add_modulo_equality(y,base+8,83)
        else:
            for c,y in pos[w].items(): m.add_modulo_equality(y,state[c]+32,83)
            for b in data['blocks']:
                ct=g['blocks'][b]['outputs']; xs=[state[c] for c in ct]
                choices=[m.new_bool_var(f'case_{b}_{kind}') for kind in range(3)]; m.add_exactly_one(choices)
                hh=[m.new_int_var(0,40,f'head_{b}_{j}') for j in range(4)]; blockheads[b]=hh
                pairings=[[(0,1),(2,3)],[(0,2),(1,3)],[(0,3),(1,2)]]
                reads=[[(0,0),(0,8),(2,16),(2,24)],[(0,0),(1,8),(0,16),(1,24)],[(0,0),(1,8),(1,16),(0,24)]]
                for kind,q in enumerate(choices):
                    for a,z in pairings[kind]:
                        m.add(plus(xs[a],33,f'neighbor_{b}_{kind}_{a}')==xs[z]).only_enforce_if(q)
                    for j,(a,amount) in enumerate(reads[kind]):
                        x=xs[a] if not amount else plus(xs[a],amount,f'read_{b}_{kind}_{j}')
                        m.add(hh[j]==x).only_enforce_if(q)
    inputs=[[edgehead[ref[1]] if ref[0]=='s' else blockheads[ref[1]][ref[2]] for ref in path] for path in g['paths']]
    return m,pos[0],inputs,g

def worker(name):
    import ortools
    from ortools.sat.python import cp_model
    inp=json.loads((HERE/(name+'.input.json')).read_bytes()); t=time.monotonic()
    m,root,hh,g=model(inp['rows']); assert not m.validate()
    if 'pinned_key' in inp:
        for c,x in root.items(): m.add(x==inp['pinned_key'].index(c))
    built=time.monotonic()-t; (HERE/(name+'.model.txt')).write_text(m.model_stats())
    s=cp_model.CpSolver(); s.parameters.num_search_workers=16; s.parameters.max_time_in_seconds=inp['budget']; s.parameters.log_search_progress=True
    t=time.monotonic(); status=s.solve(m); elapsed=time.monotonic()-t
    result=dict(status=s.status_name(status),workers=16,ortools=ortools.__version__,build_seconds=built,solve_seconds=elapsed,
        input_hash=digest(inp['rows']),pinned='pinned_key' in inp,response=s.response_stats(),model_stats=m.model_stats(),
        graph=dict(nodes=len(g['nodes']),edges=len(g['edges']),live_positions=sum(map(len,g['live'])),blocks=len(g['blocks']),cells=sum(map(len,inp['rows']))))
    if status in (cp_model.FEASIBLE,cp_model.OPTIMAL):
        key=[None]*83
        for c,x in root.items(): key[s.value(x)]=c
        assert None not in key
        inputs=[[s.value(x) for x in row] for row in hh]; assert replay(inp['rows'],key,inputs)
        result.update(key=key,key_hash=digest(key),inputs=inputs,physical_replay=True)
    save(name+'.json',result)

def call(name,rows,budget,key=None):
    inp=dict(rows=rows,budget=budget)
    if key is not None: inp['pinned_key']=key
    save(name+'.input.json',inp); started=time.monotonic()
    with (HERE/(name+'.log')).open('w') as log:
        proc=subprocess.Popen([sys.executable,'-B',__file__,'worker',name],stdout=log,stderr=subprocess.STDOUT)
        guard=False
        try: code=proc.wait(timeout=budget+60)
        except subprocess.TimeoutExpired: guard=True; proc.kill(); code=proc.wait()
    save(name+'.receipt.json',dict(pid=proc.pid,returncode=code,external_guard=guard,external_seconds=time.monotonic()-started))
    result=json.loads((HERE/(name+'.json')).read_bytes()) if (HERE/(name+'.json')).exists() else dict(status='GUARD' if guard else 'ERROR')
    print(name,result['status'],round(time.monotonic()-started,3),flush=True); return result

def main():
    corpus=ROOT/'data/corpus.json'; raw=json.loads(corpus.read_bytes())
    assert hashlib.sha256(corpus.read_bytes()).hexdigest()=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    full=[raw['full'][n] for n in raw['names']]; assert sum(map(len,full))==1036
    rows=[r[1:] for r in full]; sources=[synthetic(rows,seed) for seed in [835000,835001]]
    save('sources.json',sources); print('FULL controls generated and physically replayed',flush=True)
    pins=[call('pinned'+str(j),src['rows'],15,src['key']) for j,src in enumerate(sources)]
    controls=[]; target=None
    if all(x.get('physical_replay') for x in pins):
        for j,src in enumerate(sources):
            r=call('source'+str(j),src['rows'],300); exact=r.get('key')==src['key'] and r.get('inputs')==src['inputs']
            controls.append(dict(result=r,exact_recovery=exact))
            if not exact: break
        if len(controls)==2 and all(x['exact_recovery'] for x in controls): target=call('actual',rows,600)
    save('result.json',dict(pinned=pins,controls=controls,target=target,
        hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in
        [corpus,HERE/'PLAN.md',HERE/'run.py',HERE/'sources.json',Path(F.__file__),Path(F.B.__file__)]}))

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='worker': worker(sys.argv[2])
    else: main()
