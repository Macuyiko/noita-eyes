from branch_check import *
import copy
B=Path(__file__)
J=Z.with_suffix('.json')
j=json.loads(J.read_text())
actual=j['fit']
for f,h in j['hashes'].items():
    assert hashlib.sha256((C if f==C.name else P.with_name(f)).read_bytes()).hexdigest()==h
def audit(o,d):
    replay(o,d)
    key=o['key'];root=key['deck'];moves={int(k):p for k,p in key['actions'].items()}
    assert len(moves)==37 and len({tuple(v)for v in moves.values()})==9
    asserts=0
    for k,line in d.items():
        state=[root.index(i)for i in range(83)];ex=[]
        for t,c in enumerate(line[1:],1):
            x=state[c];assert x==o['inputs'][k][t-1]
            if moves[x]!=key['ordinary']:ex.append(t)
            state=[moves[x][p]for p in state];asserts+=1
        assert ex==o['exceptions'][k]
    assert asserts==1027 and sum(map(len,o['exceptions'].values()))==10
audit(actual,D)
# Reconstruct the four known tapes with no blind search.
rng=random.Random(2221)
for rec in j['controls']:
    d=rec['corpus']
    for k,r in D.items():
        n={'E1':25,'E2':25,'W1':25,'E3':10,'W2':6,'W3':6,'E4':21,'W4':21,'E5':21}[k]+1
        q=r[n:]
        for _ in range(10000):
            rng.shuffle(q);v=r[:n]+q
            if all(a!=b for a,b in zip(v[1:],v[2:])):break
        assert d[k]==v
for i,rec in enumerate(j['plants']):
    x=copy.deepcopy(actual);key=x['key']
    line=x['inputs'][names[i+2]]
    h=[int(y)for y,p in key['actions'].items()if p==key['ordinary']]
    for t in range(events[i+2][1],len(line)):line[t]=rng.choice(h)
    audit(x,rec['corpus'])
# Change only one-use permutations. Relabel every card in the suffix within
# the sets readable and unreadable immediately after the exceptional move.
alt=copy.deepcopy(actual);key=alt['key'];d=copy.deepcopy(D)
H=sorted(map(int,key['actions']));other=sorted(set(range(83))-set(H))
shift=dict(zip(H+other,H[1:]+H[:1]+other[1:]+other[:1]))
counts=collections.Counter(itertools.chain(*alt['inputs'].values()))
n=0
for k,tape in alt['inputs'].items():
    state=key['deck'][:]
    for i,x in enumerate(tape,1):
        p=key['actions'][str(x)]
        if p!=key['ordinary'] and counts[x]==1:
            p=[shift[y]for y in p];key['actions'][str(x)]=p;n+=1
        d[k][i]=state[x]
        tmp=[None]*83
        for z,y in enumerate(p):tmp[y]=state[z]
        state=tmp
alt['digest']=sha(key);audit(alt,d)
changed={k:[i for i,c in enumerate(v)if c!=D[k][i]]for k,v in d.items()}
for k,v in changed.items():
    expected=[]if k in ('E2','W4') else list(range(max(alt['exceptions'][k])+1,len(D[k])))
    assert v==expected
print('one-use rows',n,'changed',sum(map(len,changed.values())))
assert n==7 and sum(map(len,changed.values()))==677
B.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest()for f in [B,J,Z,P,C]},coordinates='raw zero-based [1,end)',alternative=alt,synthetic=d,changed=changed)))
