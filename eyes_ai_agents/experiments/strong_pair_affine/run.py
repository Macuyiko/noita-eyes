import hashlib,itertools,json,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]

def normalized(p):
    return [(a,0,c,1) for a in range(2,p) for c in range(1,p)]+[(1,1,c,0) for c in range(2,p)]
def graph_screen(maps,rows,p):
    graph={x:[] for x in range(p)}
    for name,m in maps.items():
        a,b=rows[name];ai=pow(a,-1,p)
        for x,y in m.items():graph[x].append((y,a,b));graph[y].append((x,ai,-ai*b%p))
    seen=set();components=[];fixed={};unused=[]
    for root in range(p):
        if not graph[root]:unused.append(root);continue
        if root in seen:continue
        forms={root:(1,0)};seen.add(root);stack=[root];z=None
        while stack:
            x=stack.pop();ax,bx=forms[x]
            for y,a,b in graph[x]:
                ay,by=a*ax%p,(a*bx+b)%p
                if y not in forms:forms[y]=(ay,by);seen.add(y);stack.append(y)
                else:
                    aa,bb=forms[y];co=(aa-ay)%p;rhs=(by-bb)%p
                    if not co:
                        if rhs:return None
                    else:
                        value=rhs*pow(co,-1,p)%p
                        if z is not None and z!=value:return None
                        z=value
        choices=[]
        for value in ([z] if z is not None else range(p)):
            values=[(a*value+b)%p for a,b in forms.values()]
            if len(set(values))==len(values):choices.append((value,sum(1<<v for v in values)))
        if not choices:return None
        if z is not None:fixed.update({x:(a*z+b)%p for x,(a,b) in forms.items()})
        components.append(dict(root=root,forms=forms,choices=choices,fixed=z))
    if len(set(fixed.values()))!=len(fixed):return None
    return dict(components=components,fixed=fixed,unused=unused)

def pack(screen,p,budget):
    components=screen['components'];selected={};nodes=0;hit=False
    def dfs(todo,used):
        nonlocal nodes,hit
        if not todo:return True
        choices=[]
        for i in todo:
            opts=[(z,m) for z,m in components[i]['choices'] if not m&used]
            if not opts:return False
            choices.append((len(opts),-len(components[i]['forms']),components[i]['root'],i,opts))
        _,_,_,i,opts=min(choices)
        rest=[j for j in todo if j!=i]
        for z,mask in opts:
            if nodes>=budget:hit=True;return False
            nodes+=1;selected[i]=z
            if dfs(rest,used|mask):return True
            del selected[i]
            if hit:return False
        return False
    got=dfs(list(range(len(components))),0)
    if not got:return None,nodes,hit
    q={}
    for i,c in enumerate(components):
        z=selected[i];q.update({x:(a*z+b)%p for x,(a,b) in c['forms'].items()})
    free=iter(sorted(set(range(p))-set(q.values())))
    for x in screen['unused']:q[x]=next(free)
    return [q[x] for x in range(p)],nodes,False

def third_check(maps,row3,screen,base,p):
    anchors=[(x,y) for x,y in row3.items() if x in screen['fixed'] and y in screen['fixed']]
    if len(anchors)<2:return dict(status='UNRESOLVED_NO_ANCHORS',anchors=anchors)
    q=screen['fixed'];x,y=anchors[0];u,v=next((u,v) for u,v in anchors[1:] if u!=x)
    a=(q[v]-q[y])*pow((q[u]-q[x])%p,-1,p)%p;b=(q[y]-a*q[x])%p
    if not a or any((a*q[x]+b-q[y])%p for x,y in anchors):return dict(status='ANCHOR_CONTRADICTION',anchors=anchors,affine=[a,b])
    joint=graph_screen({**maps,'H1':row3},{**base,'H1':(a,b)},p)
    return dict(status='LOCAL_SURVIVOR' if joint else 'JOINT_GRAPH_CONTRADICTION',anchors=anchors,affine=[a,b])

def evaluate(maps,H1,p=83):
    surviving=[];counts={};started=time.monotonic()
    for i,(a,b,c,d) in enumerate(normalized(p)):
        rows=dict(A=(a,b),B=(c,d));screen=graph_screen(maps,rows,p)
        if screen is None:continue
        h=third_check(maps,H1,screen,rows,p) if H1 is not None else None
        surviving.append(dict(index=i,rows={k:list(v) for k,v in rows.items()},fixed=screen['fixed'],third=h))
        if h:counts[h['status']]=counts.get(h['status'],0)+1
    budget=200000;spent=0;witness=None;attempts=[]
    for rec in surviving:
        if spent>=budget:break
        screen=graph_screen(maps,rec['rows'],p);q,n,timeout=pack(screen,p,budget-spent);spent+=n
        attempts.append(dict(index=rec['index'],branches=n,budget_hit=timeout,sat=q is not None))
        if q is not None:witness=dict(index=rec['index'],q=q,rows=rec['rows']);break
        if timeout:break
    return dict(parameter_cases=len(normalized(p)),local_survivors=surviving,third_counts=counts,packing_branches=spent,packing_attempts=attempts,witness=witness,seconds=time.monotonic()-started)

def oracle(maps,p):
    for q in itertools.permutations(range(p)):
        rows=[];ok=True
        for name in ['A','B']:
            pairs=list(maps[name].items());x,y=pairs[0];u,v=pairs[1]
            a=(q[v]-q[y])*pow((q[u]-q[x])%p,-1,p)%p;b=(q[y]-a*q[x])%p
            if not a or any((a*q[x]+b-q[y])%p for x,y in pairs):ok=False;break
            rows.append((a,b))
        if ok:
            (a,b),(c,d)=rows
            if ((a-1)*d-(c-1)*b)%p:return True
    return False
def tiny():
    rng=random.Random(791);checks=[]
    for i in range(128):
        p=5
        if i%2==0:
            q=rng.sample(range(p),p);inv=[q.index(x) for x in range(p)];a,b,c,d=rng.choice(normalized(p))
            maps=dict(A={x:inv[(a*q[x]+b)%p] for x in range(p)},B={x:inv[(c*q[x]+d)%p] for x in range(p)})
            h=(rng.randrange(1,p),rng.randrange(p));third={x:inv[(h[0]*q[x]+h[1])%p] for x in range(p)}
        else:maps={k:dict(enumerate(rng.sample(range(p),p))) for k in ['A','B']};third=None
        expected=oracle(maps,p);got=evaluate(maps,third,p);assert (got['witness'] is not None)==expected
        if third is not None:assert got['third_counts'].get('LOCAL_SURVIVOR',0)>0
        checks.append(dict(maps=maps,expected=expected))
    return checks

def main():
    fixtures=tiny();rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    maps=dict(A=dict(zip(rows['E4'][68:102],rows['W4'][71:105])),B=dict(zip(rows['W1'][29:57],rows['E2'][34:62])))
    H1=dict(zip(rows['E2'][39:71],rows['E2'][74:106]));inputs={}
    for i in range(4):
        rng=random.Random(791000+i);q=rng.sample(range(83),83);inv=[q.index(v) for v in range(83)];a,b,c,d=rng.choice(normalized(83));h=(rng.randrange(1,83),rng.randrange(83))
        source={k:{x:inv[(s*q[x]+t)%83] for x in m} for (k,m),(s,t) in zip(maps.items(),[(a,b),(c,d)])}
        third={x:inv[(h[0]*q[x]+h[1])%83] for x in H1}
        inputs[f'source{i}']=dict(maps=source,H1=third,truth=dict(q=q,rows=dict(A=[a,b],B=[c,d],H1=list(h))))
    inputs['actual']=dict(maps=maps,H1=H1)
    results={}
    for name,inp in inputs.items():
        result=evaluate(inp['maps'],inp['H1']);results[name]=result
        if 'truth' in inp:
            assert result['witness'] is not None
            true_rows=inp['truth']['rows'];idx=normalized(83).index((*true_rows['A'],*true_rows['B']))
            truth_case=next(r for r in result['local_survivors'] if r['index']==idx)
            assert truth_case['third']['status'] in ['LOCAL_SURVIVOR','UNRESOLVED_NO_ANCHORS']
        print(name,'local',len(result['local_survivors']),'witness',bool(result['witness']),'third',result['third_counts'],'branches',result['packing_branches'],flush=True)
    rng=random.Random(791100);rename=rng.sample(range(83),83)
    changed={k:{rename[x]:rename[y] for x,y in m.items()} for k,m in maps.items()}
    changedH={rename[x]:rename[y] for x,y in H1.items()};renamed=evaluate(changed,changedH)
    assert [r['index'] for r in renamed['local_survivors']]==[r['index'] for r in results['actual']['local_survivors']]
    assert renamed['third_counts']==results['actual']['third_counts']
    out=dict(hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in ['data/corpus.json','experiments/strong_pair_affine/PLAN.md','experiments/strong_pair_affine/run.py']},tiny=fixtures,inputs=inputs,results=results,rename=rename,renamed=renamed)
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':main()
