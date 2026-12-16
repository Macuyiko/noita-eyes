"""Two paths between tied ciphertext labels recover a step from a class bitmap."""
from private_ring_support import CORPUS,ties
from ortools.sat.python import cp_model
from pathlib import Path
import json,random
from hashlib import sha256
from itertools import product
def model(data,edges,keys,lo,hi):
    m=cp_model.CpModel()
    b={k:[0]+[m.new_bool_var(f'{k}_{t}') for t in range(1,len(data[k]))] for k in keys}
    def count(k,t):return sum(b[k][1:t])
    for k,row in b.items():
        for i in range(1,len(row)-lo+1):m.add(sum(row[i:i+lo])<=1)
        if hi:
            for i in range(1,len(row)-hi+1):m.add(sum(row[i:i+hi])>=1)
    a,c=keys
    for i in range(1,min(len(data[a]),len(data[c]))):
        if data[a][i]!=data[c][i]:break
        m.add(b[a][i]==b[c][i])
    for es in edges.values():
        seen={}
        for (k,i),(j,t) in es:
            if k not in b:continue
            m.add(b[k][i]==b[j][t])
            pair=(data[k][i],data[j][t])
            d=count(j,t)-count(k,i)
            if pair in seen:m.add(d==seen[pair])
            seen[pair]=d
    if a=='W1':
        goal=count('E2',35)-count('W1',30)-count('W1',64)+count('W1',34)
    else:
        goal=count('W4',93)-count('E4',90)+count('W4',87)-count('E4',84)
    bounds=[]
    for sense in (m.minimize,m.maximize):
        sense(goal)
        s=cp_model.CpSolver()
        s.parameters.num_search_workers=8
        s.parameters.max_time_in_seconds=5
        status=s.solve(m)
        assert status==cp_model.OPTIMAL,s.status_name(status)
        bounds.append(s.value(goal))
    if a=='E4' and (lo,hi) in [(2,12),(3,12)]:
        m.add(goal>= (17 if lo==2 else 18))
        for t in (68,84,90):
            gap=count('W4',t)-count('E4',t)
            m.minimize(gap)
            assert s.solve(m)==cp_model.OPTIMAL
            print('same-time gap before',t,s.value(gap))
            bounds.append(s.value(gap))
    return bounds

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    e=ties(data)
    assert sum(map(len,e.values()))==60
    path=[('E4',90,'W4',93),('W1',30,'E2',35),('E4',84,'W4',87),('W1',34,'W1',64)]
    assert [(data[k][i],data[j][t]) for k,i,j,t in path]==[(26,21),(21,40),(40,67),(26,67)]
    assert all(((a,i),(b,j)) in sum(e.values(),[]) for a,i,b,j in path)
    assert [next(i for i in range(1,100) if data[a][i]!=data[b][i]) for a,b in [('W1','E2'),('E4','W4')]]==[25,21]
    rng=random.Random(2089)
    # Generate independent physical walks from the same origin. Whenever a walk
    # returns to its first output at the same head, the two routes must close.
    recovered={}
    for q in range(83):
        if q==1:continue
        deck=rng.sample(range(83),83)
        origin=rng.randrange(83)
        labels=[];counts=[];pos=origin;n=0
        for t in range(1000):
            head=rng.randrange(5)
            labels.append((head,deck[pos] if head==0 else deck[(pos+head)%83]))
            counts.append(n)
            n+=int(head==0)
            pos=(pos+(q if head==0 else 1))%83
        found=False
        for i,(h,c) in enumerate(labels):
            for j in range(i+1,len(labels)):
                if labels[j]!=(h,c):continue
                d=counts[j]-counts[i]
                if not d%83:continue
                assert (1-(j-i)*pow(d,-1,83))%83==q
                recovered[q]=dict(i=i,j=j,deck_sha256=sha256(bytes(deck)).hexdigest())
                found=True;break
            if found:break
        assert found
    results=[]
    for lo,hi in [(1,None),(2,None),(2,12),(3,12),(3,10),(4,12),(4,8),(5,10),(5,8)]:
        a=model(data,e,['W1','E2'],lo,hi)
        b=model(data,e,['E4','W4'],lo,hi)
        cases={}
        for q in range(83):
            valid=[(i,j) for i in range(a[0],a[1]+1) for j in range(b[0],b[1]+1) if (q-1)*(i+j)%83==19]
            if valid:cases[q]=dict(min_abs_B=min(abs(j) for i,j in valid),B=[min(j for i,j in valid),max(j for i,j in valid)])
        print(lo,hi,a,b,len(cases),cases.get(2),flush=True)
        results.append(dict(min_gap=lo,max_gap=hi,A=a,B=b[:2],extra_minimum_W4_minus_E4_before_68_84_90_given_B_floor=b[2:],passing_interval=cases))
    p=Path(__file__)
    files=[p,CORPUS,p.with_name('paperclip_hidden_predecessor.py'),p.with_name('paperclip_three_distances.py')]
    p.with_suffix('.json').write_text(json.dumps(dict(path=path,seed=2089,recovered=recovered,profiles=results,coordinates='raw zero-based header-inclusive common raw1',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in files}),indent=1))
if __name__=='__main__':main()
