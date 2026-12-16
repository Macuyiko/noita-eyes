"""Independent ordered-pair orbit walks, batch saturation and cyclic lifts."""
import collections,hashlib,importlib.util,itertools,json,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def valid(R,maps):
    n=len(R)
    if sorted(R)!=list(range(n))or any(R[x]==x or R[R[R[x]]]!=x for x in range(n)):return False
    for m in maps:
        for x in m:
            for y in m:
                if x!=y and ((R[x]==y)!=(R[m[x]]==m[y])):return False
    return True
def build(n,maps):
    unseen=set(itertools.permutations(range(n),2));ops=maps+[{v:k for k,v in m.items()}for m in maps];classes=[]
    while unseen:
        root=min(unseen);seen={root};todo=[root]
        for x,y in todo:
            for m in ops:
                if x in m and y in m:
                    pair=(m[x],m[y])
                    if pair not in seen:seen.add(pair);todo.append(pair)
        unseen-=seen;classes.append(sorted(seen))
    classes.sort();index={p:c for c,edges in enumerate(classes)for p in edges};allowed=[];rows=[[]for _ in range(n)]
    for c,edges in enumerate(classes):
        ok=len(set(x for x,y in edges))==len(edges)==len(set(y for x,y in edges))and all((y,x)not in edges for x,y in edges);allowed.append(ok)
        if ok:
            for x,y in edges:rows[x].append(c)
    return classes,index,allowed,rows
def saturate(state,c,model):
    classes,index,allowed,rows=model;q=state.copy();selected={c};done=set()
    while selected-done:
        current=selected-done;done|=current
        for choice in current:
            if not allowed[choice]:return None
            for x,y in classes[choice]:
                if x in q and q[x]!=y:return None
                q[x]=y
        if len(q)!=len(set(q.values()))or any(q.get(y)==x for x,y in q.items()):return None
        for x,y in list(q.items()):
            if y in q:
                z=q[y]
                if z==x:return None
                selected.add(index[z,x])
    return q
def proofcheck(proof,state,model):
    classes,index,allowed,rows=model;row=proof['row'];assert row not in state;inv={v:k for k,v in state.items()}
    choices=[c for c in rows[row]if all(state.get(x,y)==y and inv.get(y,x)==x for x,y in classes[c])]
    assert [c for c,p in proof['children']]==choices
    for c,child in proof['children']:
        q=saturate(state,c,model)
        if child is None:assert q is None
        else:assert q is not None;proofcheck(child,q,model)
def auditfit(n,maps,fit):
    model=build(n,maps);assert len(model[0])==fit['classes']and sum(model[2])==fit['valid_classes']and [len(row)for row in model[3]]==fit['root_domains']
    if fit['status']=='SAT':assert valid(fit['R'],maps)and digest(fit['R'])==fit['key_sha256']
    elif fit['status']=='EXHAUSTED':proofcheck(fit['proof'],{},model)
    else:assert fit['status']=='UNKNOWN'and fit['proof']is None
def lift(R,maps):
    unused=set(range(len(R)));blocks=[]
    while unused:
        x=min(unused);block=[x,R[x],R[R[x]]];assert len(set(block))==3;blocks.append(block);unused-=set(block)
    loc={x:(b,i)for b,block in enumerate(blocks)for i,x in enumerate(block)};out=[]
    for m in maps:
        target={};shift={}
        for x,y in m.items():
            b,i=loc[x];c,j=loc[y];d=(j-i)%3;assert target.get(b,c)==c and shift.get(b,d)==d;target[b]=c;shift[b]=d
        assert len(set(target.values()))==len(target)
        free=[b for b in range(len(blocks))if b not in target.values()]
        for b,c in zip([b for b in range(len(blocks))if b not in target],free):target[b]=c;shift[b]=0
        p=[blocks[target[loc[x][0]]][(loc[x][1]+shift[loc[x][0]])%3]for x in range(len(R))]
        assert sorted(p)==list(range(len(R)))and all(p[x]==y for x,y in m.items())and all(p[R[x]]==R[p[x]]for x in range(len(R)))
        out.append(dict(permutation=p,blocks=[target[b]for b in range(len(blocks))],shifts=[shift[b]for b in range(len(blocks))]))
    key=dict(R=R,triples=blocks,operators=out);return dict(key=key,key_sha256=digest(key),scope='necessary local C3 frame geometry only; not physical input/key/PT recovery')
def main():
    begin=time.monotonic();rec=json.loads((HERE/'result.json').read_bytes());inp=json.loads((HERE/'inputs.json').read_bytes());tiny=json.loads((HERE/'tiny.json').read_bytes())
    for p,h in rec['hashes'].items():assert sha(ROOT/p)==h
    negative=0
    for case in tiny:
        n=case['n'];maps=[{int(k):v for k,v in m.items()}for m in case['maps']];truth=[p for p in itertools.permutations(range(n))if valid(p,maps)]
        assert len(truth)==case['truth']and case['fit']['status']==('SAT'if truth else'EXHAUSTED');auditfit(n,maps,case['fit']);negative+=not truth
    assert len(tiny)==60
    for src,fit in zip(inp['sources'],rec['sources'],strict=True):
        maps=[{int(k):v for k,v in m.items()}for m in src['maps']];assert valid(src['R'],maps)
        assert digest(dict(chart=src['chart'],actions=src['actions'],R=src['R']))==src['key_sha256']and sorted(src['chart'])==list(range(84))
        for m,g in zip(maps,src['actions']):
            assert sorted(g['blocks'])==list(range(28))and all(0<=d<3 for d in g['shifts'])
            for x,y in m.items():
                s=src['chart'][x];target=3*g['blocks'][s//3]+(s%3+g['shifts'][s//3])%3;assert src['chart'][y]==target
        auditfit(84,maps,fit);assert fit['status']=='SAT'
    tpath=ROOT/'experiments/moving_pair_dial_quotient/check.py';spec=importlib.util.spec_from_file_location('transport',tpath);tr=importlib.util.module_from_spec(spec);spec.loader.exec_module(tr)
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    geometry={};outcomes={}
    for external in [False,True]:
        for trim in [0,1]:
            name=f'raw{int(external)}_h5trim{trim}';maps=tr.transport(rows,external,trim);assert maps==[{int(k):v for k,v in m.items()}for m in inp['cases'][name]]
            fit=rec['actual'].get(name)
            if fit is None:continue
            auditfit(84,maps,fit);outcomes[name]=fit['status']
            if fit['status']=='SAT':geometry[name]=lift(fit['R'],maps)
    (HERE/'geometry.json').write_text(json.dumps(geometry,indent=2)+'\n')
    out=dict(passed=True,tiny=60,tiny_negative_proofs=negative,source_statuses=[f['status']for f in rec['sources']],actual=outcomes,
        geometry_keys={n:g['key_sha256']for n,g in geometry.items()},result_sha256=sha(HERE/'result.json'),checker_sha256=sha(Path(__file__)),
        independent_transport_sha256=sha(tpath),geometry_sha256=sha(HERE/'geometry.json'),seconds=time.monotonic()-begin)
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
