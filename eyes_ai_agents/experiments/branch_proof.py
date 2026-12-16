from branch_eleven import *
from branch_check import replay,sha,bounds
import random
F=Path(__file__)
def construct(file):
    first,A,H,*loc=[list(map(int,l.split()))for l in file.read_text().splitlines()]
    assert first[1]==0
    t,u,z=list(itertools.product(range(60,64),range(25,28),range(10,13)))[first[0]]
    sites,charts,_=build(D,t,u,z)
    for r in loc:
        q=iter(sorted(set(range(83))-set(r)))
        for i in range(83):
            if r[i]<0:r[i]=next(q)
        assert sorted(r)==list(range(83))
    def at(k,t):
        x=loc[k]
        for _ in range(t):x=[A[j]for j in x]
        return x
    moves={str(i):A for i,v in enumerate(H)if v==1}
    for j,(n,i,k)in enumerate(sites,1):
        a,b=at(n,i),at(j,i+1)
        h=a[D[k][i]]
        assert H[h]==2 and str(h)not in moves
        moves[str(h)]=[b[a.index(x)]for x in range(83)]
    root=at(0,1)
    key=dict(deck=[root.index(i)for i in range(83)],actions=moves,ordinary=A)
    return dict(key=key,digest=sha(key),inputs=decodekey(key,D))
def decodekey(key,d):
    tape={}
    for k,row in d.items():
        state=[key['deck'].index(c)for c in range(83)]
        tape[k]=[]
        for c in row[1:]:
            h=state[c];tape[k].append(h)
            state=[key['actions'][str(h)][i]for i in state]
    return tape
def events_of(o):
    key=o['key']
    return {k:[i for i,h in enumerate(v,1) if key['actions'][str(h)]!=key['ordinary']]for k,v in o['inputs'].items()}
def check(o):
    assert decodekey(o['key'],D)==o['inputs']
    replay(o,D)
    tape=o['inputs']
    tied=weak(D)
    assert len(tied)==60
    assert all(tape[k][i-1]==tape[l][j-1]for (k,i),(l,j)in tied)
    assert len(set(itertools.chain(*tape.values())))==len(o['key']['actions'])==37
    e=events_of(o)
    print(e)
    assert sum(map(len,e.values()))==11
    return e
if __name__=='__main__':
    o=construct(F.parents[1]/'tmp/branch_eleven_best.txt')
    e=check(o)
    print(o['digest'])
    F.with_suffix('.json').write_text(json.dumps(o))
