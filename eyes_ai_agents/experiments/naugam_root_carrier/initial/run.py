import hashlib,itertools,json,math,pathlib,time

HERE=pathlib.Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,value):(HERE/name).write_text(json.dumps(value,indent=2)+'\n')
def digest(obj):return hashlib.sha256(json.dumps(obj,separators=(',',':')).encode()).hexdigest()

def carrier(root,seen,d):
    n=len(root);assert math.gcd(d,n)==1 and len(seen)<n
    out=[None]*n
    # Fill each seen run backwards from its uniquely anchored unseen end.
    for anchor,c in enumerate(root):
        if c in seen:continue
        out[anchor]=c;q=(anchor-d)%n
        while root[q]in seen:
            assert out[q]is None
            out[q]=c;q=(q-d)%n
    assert all(x is not None for x in out)
    return out

def explore(n,d,s,hook=None):
    stats=[0,0,0]
    def dfs(state,seen,words,outputs):
        t=len(outputs);m=carrier(list(range(n)),seen,d);stats[0]+=1
        if hook:hook(n,d,s,state,seen,t,m)
        for h,c in enumerate(state):
            if c in seen:continue
            assert m[(h-t*s)%n]==c,(n,d,s,words,outputs,h,c,m)
            stats[1]+=1
            # Check full stationary basin, not only the head membership.
            if hook:stats[2]+=1
            if t+1<n-1:
                nxt=state.copy();q=(h+d)%n;nxt[h],nxt[q]=nxt[q],nxt[h]
                nxt=nxt[-s:]+nxt[:-s]if s else nxt
                dfs(nxt,seen|{c},words+[h],outputs+[c])
    dfs(list(range(n)),set(),[],[])
    return dict(prefixes=stats[0],fresh_heads=stats[1])

def equations():
    tested=0;systems=0;unanchored=[]
    for n in [3,4]:
        for d in range(1,n):
            if math.gcd(d,n)!=1:continue
            for mask in range(1<<n):
                seen={q for q in range(n)if mask>>q&1};solutions=[]
                for value in itertools.product(range(n),repeat=n):
                    tested+=1
                    if all(value[q]==(value[(q+d)%n]if q in seen else q)for q in range(n)):
                        solutions.append(value)
                if len(seen)<n:
                    assert solutions==[tuple(carrier(list(range(n)),seen,d))];systems+=1
                else:assert len(solutions)==n;unanchored.append([n,d,len(solutions)])
    return dict(systems=systems,assignments=tested,all_seen_unanchored=unanchored)

def boundary():
    for n in range(3,6):
        for d in range(1,n):
            if math.gcd(d,n)!=1:continue
            for s in range(n):
                for length in range(2,6):
                    for words in itertools.product(range(n),repeat=length):
                        state=list(range(n));out=[]
                        for t,h in enumerate(words):
                            c=state[h]
                            if len(out)!=len(set(out)) and c not in out:
                                m=carrier(list(range(n)),set(out),d)
                                if m[(h-t*s)%n]!=c:
                                    return dict(n=n,d=d,s=s,words=list(words[:t+1]),outputs=out+[c],
                                        target_raw=t,stationary_head=(h-t*s)%n,carrier=m[(h-t*s)%n],target=c)
                            out.append(c);q=(h+d)%n;state[h],state[q]=state[q],state[h]
                            state=state[-s:]+state[:-s]if s else state
    raise AssertionError('boundary not found')

def targets(rows):
    result=[]
    for panel,row in enumerate(rows):
        prior=[]
        for t,c in enumerate(row):
            if c in prior:break
            result.append(dict(panel=panel,raw=t,target=c,prior=prior.copy()))
            prior.append(c)
    return result

def main():
    assert not(HERE/'result.json').exists()
    start=time.perf_counter();finite=[]
    for n in range(3,8):
        for d in range(1,n):
            if math.gcd(d,n)!=1:continue
            for s in range(n):
                rec=explore(n,d,s);finite.append(dict(n=n,d=d,s=s,**rec))
        print('FINITE',n,sum(r['fresh_heads']for r in finite if r['n']==n),flush=True)
    eq=equations();bad=boundary()
    corpus=ROOT/'data/corpus.json';raw=json.loads(corpus.read_bytes())
    assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    actual=[raw['full'][name]for name in raw['names']]
    cp=ROOT/'experiments/naugam_fixed_origin_s7/control_rows.json';control=json.loads(cp.read_bytes())
    sp=ROOT/'experiments/naugam_two_card_tree/sources.json';source=json.loads(sp.read_bytes())[1]
    rules={'actual':targets(actual),'control':targets(control)}
    known=0
    for words,row in zip(source['inputs'],control):
        state=source['key'].copy();seen=set();unique=True
        for t,(h,c)in enumerate(zip(words,row)):
            assert state[h]==c
            if c in seen:unique=False
            if unique:
                m=carrier(source['key'],seen,34);assert m[(h-t*7)%83]==c;known+=1
            seen.add(c);q=(h+34)%83;state[h],state[q]=state[q],state[h]
            state=state[-7:]+state[:-7]
    assert known==len(rules['control'])
    save('targets.json',rules)
    result=dict(status='PASS',finite=finite,equations=eq,boundary=bad,
        target_counts={name:len(r)for name,r in rules.items()},known_control_queries=known,
        source_key_sha256=digest(source['key']),source_inputs_sha256=digest(source['inputs']),
        hashes={str(p.relative_to(ROOT)):sha(p)for p in[HERE/'PLAN.md',HERE/'run.py',HERE/'targets.json',corpus,cp,sp]},
        seconds=time.perf_counter()-start)
    save('result.json',result);print(json.dumps({k:v for k,v in result.items()if k not in ['finite','hashes']}),flush=True)
if __name__=='__main__':main()
