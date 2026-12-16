import hashlib,itertools,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
CHARTS=[(0,1)+p for p in itertools.permutations([2,3,4])]
WINDOWS=[('H1','E2',39,'E2',74,32),('H2','E4',57,'E5',58,33),('H3','E4',68,'W4',71,34)]
digits=lambda v:[v//25,v//5%5,v%5]
def vector(v,chart):return [chart[c] for c in digits(v)]
def det(a):return (a[0][0]*(a[1][1]*a[2][2]-a[1][2]*a[2][1])-a[0][1]*(a[1][0]*a[2][2]-a[1][2]*a[2][0])+a[0][2]*(a[1][0]*a[2][1]-a[1][1]*a[2][0]))%5
def apply(value,chart,a,b):
    x=vector(value,chart);inverse=[chart.index(i) for i in range(5)]
    y=[inverse[(b[j]+sum(a[j][k]*x[k] for k in range(3)))%5] for j in range(3)]
    return 25*y[0]+5*y[1]+y[2]

def fit(source,target,chart):
    pivots={};used=16
    for index,(s,t) in enumerate(zip(source[:used],target[:used],strict=True)):
        row=[1]+vector(s,chart)+vector(t,chart);weights={index:1}
        for col in sorted(pivots):
            if row[col]:
                old,coeff=pivots[col];scale=row[col]
                row=[(x-scale*y)%5 for x,y in zip(row,old)]
                for i,c in coeff.items():weights[i]=(weights.get(i,0)-scale*c)%5
        pivot=next((i for i in range(4) if row[i]),None)
        if pivot is None:
            if any(row[4:]):
                dim=next(i for i in range(3) if row[4+i]);return dict(status='INCONSISTENT_PREFIX',certificate=dict(output_coordinate=dim,residue=row[4+dim],terms=[[i,c] for i,c in sorted(weights.items()) if c]))
            continue
        factor=pow(row[pivot],-1,5);row=[v*factor%5 for v in row];weights={i:c*factor%5 for i,c in weights.items() if c}
        pivots[pivot]=(row,weights)
    if len(pivots)<4:return dict(status='UNKNOWN_UNDERDETERMINED',rank=len(pivots))
    solution=[[0]*3 for _ in range(4)]
    for col in reversed(range(4)):
        row,_=pivots[col]
        for j in range(3):solution[col][j]=(row[4+j]-sum(row[k]*solution[k][j] for k in range(col+1,4)))%5
    b=solution[0];a=[[solution[k+1][j] for k in range(3)] for j in range(3)];key=dict(chart=list(chart),A=a,b=b)
    assert all(apply(s,chart,a,b)==t for s,t in zip(source[:16],target[:16],strict=True))
    if det(a)==0:return dict(status='UNIQUE_SINGULAR',key=key,key_sha256=sha(canonical(key)))
    predicted=[apply(s,chart,a,b) for s in source[16:]]
    okay=[i+16 for i,(x,y) in enumerate(zip(predicted,target[16:],strict=True)) if x==y]
    wrong=[i+16 for i,(x,y) in enumerate(zip(predicted,target[16:],strict=True)) if x!=y]
    return dict(status='COMPATIBLE_LOCAL_AFFINE_MAP' if not wrong else 'FROZEN_PREDICTION_FAIL',key=key,key_sha256=sha(canonical(key)),predictions=predicted,correct=okay,wrong=wrong)

def allcharts(source,target):return [dict(chart=list(c),**fit(source,target,c)) for c in CHARTS]

def main():
    rng=random.Random(272001);plants=[]
    for chart in CHARTS:
        while True:
            a=[[rng.randrange(5) for _ in range(3)] for _ in range(3)]
            if det(a):break
        b=[rng.randrange(5) for _ in range(3)]
        source=[0,1,5,25]+rng.sample([v for v in range(125) if v not in [0,1,5,25]],79)
        source[-8:]=source[:8]  # Retain repeated-symbol consistency as well.
        target=[apply(s,chart,a,b) for s in source];results=allcharts(source,target)
        truth=results[CHARTS.index(chart)];assert truth['status']=='COMPATIBLE_LOCAL_AFFINE_MAP' and len(truth['correct'])==67
        assert truth['key']==dict(chart=list(chart),A=a,b=b)
        damaged=list(target);damaged[16]=(damaged[16]+1)%125;negative=allcharts(source,damaged)
        assert all(c['status'] not in ['COMPATIBLE_LOCAL_AFFINE_MAP','UNKNOWN_UNDERDETERMINED'] for c in negative)
        key=dict(chart=list(chart),A=a,b=b)
        plants.append(dict(source=source,target=target,key=key,key_sha256=sha(canonical(key)),input_sha256=sha(canonical(source)),full_grid_output=[apply(v,chart,a,b) for v in range(125)],results=results,damaged=damaged,negative=negative))
    cp=R/'data/corpus.json';raw=cp.read_bytes();assert sha(raw)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    full=json.loads(raw)['full'];assert sum(map(len,full.values()))==1036;actual=[]
    for name,a,x,b,y,length in WINDOWS:
        source=full[a][x:x+length];target=full[b][y:y+length]
        actual.append(dict(name=name,left=[a,x,x+length],right=[b,y,y+length],source=source,target=target,results=allcharts(source,target)))
    result=dict(corpus_sha256=sha(raw),code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()),charts=CHARTS,training_pairs=16,coordinates='raw0basedheaderinclusivehalfopen; tuples canonical base5 digits',plants=plants,actual=actual,exposure='All actual data previously inspected. Synthetic suffixes held out from all chart fits; all prefix-compatible keys retained.')
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(plants=len(plants),plant_prefix_keys=[sum('key' in c for c in p['results']) for p in plants],actual={p['name']:[dict(chart=c['chart'],status=c['status'],certificate=c.get('certificate')) for c in p['results']] for p in actual})))
if __name__=='__main__':main()
