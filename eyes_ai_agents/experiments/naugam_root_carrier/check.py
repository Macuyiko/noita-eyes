import hashlib,itertools,json,math,pathlib,time

HERE=pathlib.Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def exit_label(root,seen,x,d):
    for _ in root:
        if root[x]not in seen:return root[x]
        x=(x+d)%len(root)
    raise AssertionError('unanchored component')

def finite(n,d,s):
    prefixes=checks=0
    # Independent representation: stationary deck, no physical rotations.
    # Advance a stationary swap by converting physical heads with the clock.
    stack=[(list(range(n)),frozenset(),0)]
    while stack:
        state,seen,t=stack.pop();prefixes+=1
        for h in range(n):
            x=(h-t*s)%n;c=state[x]
            if c in seen:continue
            assert exit_label(list(range(n)),seen,x,d)==c
            checks+=1
            if t+1<n:
                nxt=state.copy();partner=(x+d)%n
                nxt[x],nxt[partner]=nxt[partner],nxt[x]
                stack.append((nxt,seen|{c},t+1))
    return dict(prefixes=prefixes,fresh_heads=checks)

def main():
    start=time.perf_counter();r=json.loads((HERE/'result.json').read_bytes());assert r['status']=='PASS'
    for p,h in r['hashes'].items():assert sha(ROOT/p)==h,p
    total=0
    for rec in r['finite']:
        n,d,s=(rec[x]for x in ['n','d','s']);v=finite(n,d,s)
        assert v=={k:rec[k]for k in v};total+=v['fresh_heads']
    # All masks: independently find exits and test the recurrence at every slot.
    anchored=0;maskchecks=0
    for n in range(3,8):
        for d in range(1,n):
            if math.gcd(d,n)!=1:continue
            for mask in range((1<<n)-1):
                seen={q for q in range(n)if mask>>q&1}
                value=[exit_label(list(range(n)),seen,q,d)for q in range(n)]
                assert all(value[q]==(value[(q+d)%n]if q in seen else q)for q in range(n))
                maskchecks+=1
                if n<=4:
                    sols=[a for a in itertools.product(range(n),repeat=n)
                        if all(a[q]==(a[(q+d)%n]if q in seen else q)for q in range(n))]
                    assert sols==[tuple(value)];anchored+=1
    assert anchored==r['equations']['systems']==44
    bad=r['boundary'];n=bad['n'];state=list(range(n));seen=set();out=[]
    for t,h in enumerate(bad['words']):
        c=state[h];out.append(c)
        if t==bad['target_raw']:
            assert len(seen)<t and c not in seen
            assert exit_label(list(range(n)),seen,(h-t*bad['s'])%n,bad['d'])!=c
        seen.add(c);q=(h+bad['d'])%n;state[h],state[q]=state[q],state[h]
        s=bad['s'];state=state[-s:]+state[:-s]if s else state
    assert out==bad['outputs']
    rules=json.loads((HERE/'targets.json').read_bytes())
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());actual=[raw['full'][name]for name in raw['names']]
    control=json.loads((ROOT/'experiments/naugam_fixed_origin_s7/control_rows.json').read_bytes())
    source=json.loads((ROOT/'experiments/naugam_two_card_tree/sources.json').read_bytes())[1]
    ends={}
    for name,rows in [('actual',actual),('control',control)]:
        expected=[];ends[name]=[]
        for i,row in enumerate(rows):
            stop=next((t for t,c in enumerate(row)if c in row[:t]),len(row));ends[name].append(stop)
            expected.extend(dict(panel=i,raw=t,target=row[t],prior=row[:t])for t in range(stop))
        assert expected==rules[name] and len(expected)==r['target_counts'][name]
    checked=0
    for words,row in zip(source['inputs'],control):
        stationary=source['key'].copy();seen=set();unique=True
        for t,(h,c)in enumerate(zip(words,row)):
            x=(h-t*7)%83;assert stationary[x]==c
            if c in seen:unique=False
            if unique:assert exit_label(source['key'],seen,x,34)==c;checked+=1
            seen.add(c);q=(x+34)%83;stationary[x],stationary[q]=stationary[q],stationary[x]
    assert checked==r['known_control_queries']==114
    # Necessary membership is deliberately weaker than exact position.
    root=[0,1,2];seen={0};physical=[1,0,2]
    assert exit_label(root,seen,1,1)==1 and physical[1]!=1
    audit=dict(status='PASS',physical_fresh_head_checks=total,all_mask_systems=maskchecks,
        exhaustive_assignment_systems=anchored,known_control_queries=checked,
        first_repeat_raw=ends,boundary_verified=True,not_exact_location_verified=True,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in [HERE/'check.py',HERE/'result.json',HERE/'targets.json',HERE/'run.py',HERE/'PLAN.md',HERE/'THEOREM.md',HERE/'RESULTS.md']})
    path=HERE/'audit.json'
    if path.exists():assert json.loads(path.read_bytes())==audit
    else:path.write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(dict(status='PASS',physical_fresh_head_checks=total,first_repeat_raw=ends,seconds=time.perf_counter()-start)))
if __name__=='__main__':main()
