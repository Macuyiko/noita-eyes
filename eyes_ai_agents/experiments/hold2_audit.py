from hold2_project import *
import ortools
file=Path(__file__)
def sha(b):return hashlib.sha256(b).hexdigest()
def get(n):return json.loads(file.with_name('hold2_'+n+'.json').read_bytes())
control,raw=get('project')
assert len(control)==8 and all(x[1]=='OPTIMAL' for x in control)
out={tuple(x[0]):x[1] for x in raw}
for n in ('retry','final'):
    for p,q,*_ in get(n):
        assert out[tuple(p)]=='UNKNOWN'
        out[tuple(p)]=q
assert set(out)==set(pairs) and len(pairs)==85
assert [p for p in pairs if out[p]!='OPTIMAL']==[(0,41)]
assert out[0,41]=='INFEASIBLE'
T={(k,t):c for k,r in D.items()for t,c in enumerate(tokens(r[2:],r[1]),2)}
assert len(set(T.values()))==82
def profile(rows):
    tok={(k,t):c for k,r in rows.items()for t,c in enumerate(tokens(r[2:],r[1]),2)}
    g=defaultdict(set)
    for a,b in ties:g[tok[a]].add(tok[b]);g[tok[b]].add(tok[a])
    seen=set(); comps=[]
    for x in g:
        if x in seen:continue
        l=[x];seen.add(x)
        for z in l:
            for v in g[z]-seen:seen.add(v);l.append(v)
        comps.append((len(l),sum(c in l for c in tok.values())))
    return sorted(comps,reverse=True)
result=dict(coordinates='raw zero-based header-inclusive [1,end)',version=ortools.__version__,profiles={'target':profile(D)},keys={},counts=dict(Counter(out.values())))
for i,steps in enumerate([(2,3),(17,18),(0,41),(2,43),(16,22),(0,1),(29,63),(15,56)]):
    seed=22471+i
    rows,key=plant(seed,steps);replay(rows,key)
    deck,kind,_,tape=key
    result['keys'][seed]=sha(bytes(deck+list(steps)+[kind.get(h,2)for h in range(82)]))
    if i<2:
        result['profiles'][seed]=profile(rows)
        for mode in ('pinned','pair','blind','schedule','two','four'):
            v=get(str(seed)+'_'+mode)
            assert v['deck_sha']==sha(bytes(deck))
            if mode in ('pinned','four','schedule'):
                assert v['replay'] and v['true_deck'] and v['correct_inputs']==1027
            else:assert v['status']=='UNKNOWN' and v['branches']>0
result['hashes']={p.name:sha(p.read_bytes())for p in [C]+[file.with_name(x+'.py')for x in ('branch_phase','branch_min','hold_class')]+list(file.parent.glob('hold2*.py'))+[q for q in file.parent.glob('hold2*.json') if q.stem!=file.stem]}
print(result['counts'],result['profiles'])
file.with_suffix('.json').write_text(json.dumps(result,indent=2))
