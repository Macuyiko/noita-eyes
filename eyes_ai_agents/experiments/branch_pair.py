from branch_check import *
R=Path(__file__)
T=P.with_suffix('.txt')
A,H,*L=json.loads(T.read_text())
# loc[c] at raw t = A^t of the parent chart coordinate
def at(v,t):
    for _ in range(t):v=[A[x] for x in v]
    return v
def masks(chart):
    a=[[1]*83 for _ in range(83)]
    for c,t,b in chart:
        for i,j in enumerate(at(list(range(83)),t)):
            if H[j]!=b:a[c][i]=0
    return a
charts=[]
for line in build(D).decode().splitlines()[1:]:
    r=list(map(int,line.split()))[1:]
    charts.append(list(zip(r[::3],r[1::3],r[2::3])))
parents=[masks(chart) for chart in charts[:2]]
slots=[[],[]]
for i,(k,t,l) in enumerate(events[1:]):
    slots[int(k=='E2')].append((D[l][t],t))
allowed=[]
for i,(k,t,l) in enumerate(events[1:]):
    allowed.append(masks([(c,j-t-1,b) for c,j,b in charts[i+1]]))
def before(i,decks=L):
    k,t,l=events[i+1]
    return at(decks[int(k=='E2')],t)
def post(i,decks=L):
    return at(decks[i+1],events[i+1][1]+1)
def transform(i,decks=L):
    x=before(i,decks);y=post(i,decks)
    return [y[x.index(h)] for h in range(83)]
def conflicts(i,j,decks=L):
    a=before(i,decks);b=before(j,decks)
    return [x for x in range(83) if not any(u and v for u,v in zip(allowed[i][a.index(x)],allowed[j][b.index(x)]))]
def textin():
    data=A+L[0]+L[1]+[t for k,t,l in events[1:]]+[D[l][t]for k,t,l in events[1:]]
    return (' '.join(map(str,data))+'\n'+'\n'.join(''.join(map(str,z))for a in parents+allowed for z in a)+'\n').encode()
if __name__=='__main__':
    print([len(conflicts(i,j))for i,j in itertools.combinations(range(8),2)])
    for i in range(8):
        assert all(allowed[i][c][v]for c,v in enumerate(post(i)))
    R.with_suffix('.in').write_bytes(textin())
