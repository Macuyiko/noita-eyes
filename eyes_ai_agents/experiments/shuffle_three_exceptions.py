from shuffle_tree import *
from ortools.sat.python import cp_model
from pathlib import Path
import time
def constrained(chords,g):
    coords,depth,pairs=g
    index={x:i for i,x in enumerate(doc['key']['deck'])}
    m=cp_model.CpModel()
    rank=[m.new_int_var(0,82,f'r{i}') for i in range(83)]
    m.add_all_different(rank)
    m.add(rank[0]==0)
    for i in range(68,102):
        a,b=index[data['E4'][i]],index[data['W4'][i+3]]
        m.add_modulo_equality(rank[b],rank[a]+3,83)
    special=[]
    for k in chords:
        x,d=pairs[k]
        v=m.new_int_var(0,82,'special')
        m.add_modulo_equality(v,rank[x]+83-d,83);special.append(v)
    m.add_all_different(special)
    ordinary={(x,d) for k,(x,d) in pairs.items() if k not in chords and k[0] in ('E2','W1')}
    ordinary.update((index[c],i%83) for k,n in [('E4',102),('W4',105)] for i,c in enumerate(data[k][:n]))
    if set(pairs[k] for k in chords)&ordinary:return
    for x,d in sorted(ordinary):
        for v in special:
            m.add(rank[x]-d!=v);m.add(rank[x]-d+83!=v)
    s=cp_model.CpSolver()
    s.parameters.num_search_workers=8
    s.parameters.max_time_in_seconds=4
    status=s.solve(m)
    print(chords,s.status_name(status),flush=True)
    if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):return
    rho=np.array([s.value(x) for x in rank])
    def slot(a):return (rho[coords[a]]-depth[a])%N
    rows=[np.roll(np.arange(N),-1).tolist()]
    classes=[0]*N
    for k,val in zip(chords,special):
        a,b,h=edges[k]
        classes[s.value(val)]=len(rows)
        rows.append(slot(a)[R[h]][slot(b).argsort()].tolist())
    deck=np.array(doc['key']['deck'])[rho.argsort()].tolist()
    key=dict(deck=deck,rows=rows,classes=classes)
    return dict(key=key,chords=chords)
def replay(key):
    deck,rows,classes=[key[k] for k in ('deck','rows','classes')]
    inputs={}
    for k,row in data.items():
        state=deck;inputs[k]=[]
        for c in row:
            h=state.index(c)
            inputs[k].append(h)
            state=[state[j] for j in rows[classes[h]]]
    failed=[]
    for name,(a,i,b,j,n) in windows.items():
        for t in range(n):
            if inputs[a][i+t]!=inputs[b][j+t]:failed.append((name,t))
    assert failed==[('W1S',0)]
    return inputs
def main():
    for t in [25,28,30,31,32,33,26,27,29,24,1,0]:
        chords=[('E2',t),groups['W1',63],groups['E2',69]]
        g=gauge(chords+[('W4',0)])
        if g is None:continue
        res=constrained(chords,g)
        if res:
            res['inputs']=replay(res['key'])
            path=Path(__file__)
            res.update(coordinates='raw zero-based header-inclusive common raw0',windows=windows,key_hash=sha256(json.dumps(res['key']).encode()).hexdigest(),hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in [src,path,p,prior]})
            path.with_suffix('.json').write_text(json.dumps(res,indent=1))
            for k,xx in res['inputs'].items():print(k,[(i,h) for i,h in enumerate(xx) if res['key']['classes'][h]])
            return
    raise ValueError
if __name__=='__main__':main()
