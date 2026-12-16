from pathlib import Path
import json,itertools,math,random
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CORPUS=ROOT/'data/corpus.json'
KEY=HERE.parent/'three_slot_chart_join/full_panel.json'

def replay(chart,word):
    state=list(range(2*len(chart)+1))
    out=[]
    for u in word:
        h=2*u+1;t=h+1;z=chart[u];out.append(state[h])
        state[h],state[t],state[z]=state[z],state[h],state[t]
    return out

def maxima(chart,mapping,ct):
    size=2*len(chart)+1
    inverse={v:k for k,v in mapping.items()};m=dict(mapping)
    nodes=0;best=0;example=None
    def visit(i,state):
        nonlocal nodes,best,example
        nodes+=1
        if i>best or example is None:best=i;example=dict(m)
        if i==len(ct):return
        c=ct[i]
        for u,z in enumerate(chart):
            h=2*u+1;t=h+1;v=state[h]
            if (v in m and m[v]!=c) or (c in inverse and inverse[c]!=v):continue
            fresh=c not in inverse
            if fresh:m[v]=c;inverse[c]=v
            state[h],state[t],state[z]=state[z],state[h],state[t]
            visit(i+1,state)
            state[h],state[t],state[z]=state[t],state[z],state[h]
            if fresh:del m[v];del inverse[c]
            if best==len(ct):return
    visit(0,list(range(size)))
    return dict(maximum=best,nodes=nodes,witness=example)

def main():
    rows=json.loads(CORPUS.read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    r=json.loads(KEY.read_bytes());z=r['recipe'];w=r['word'];m=dict(zip(replay(z,w),rows['E2']))
    assert len(set(m.values()))==len(m)==62
    result={k:maxima(z,m,ct) for k,ct in rows.items() if k!='E2'}
    rng=random.Random(1001)
    for _ in range(40):
        z2=[0,rng.randrange(3)];deck=rng.sample(range(5),5);mapping=dict(enumerate(deck[:2]))
        ct=rng.choices(range(5),k=7)
        best=0
        for perm in itertools.permutations(deck[2:]):
            d=deck[:2]+list(perm)
            for j,c in enumerate(ct):
                h=d.index(c)
                if h%2==0:break
                best=max(best,j+1);t=h+1;s=z2[(h-1)//2]
                d[h],d[t],d[s]=d[s],d[h],d[t]
        assert maxima(z2,mapping,ct)['maximum']==best
    (HERE/'completions.json').write_text(json.dumps(result,indent=2))
    print([(k,v['maximum'],v['nodes']) for k,v in result.items()])
if __name__=='__main__':main()
