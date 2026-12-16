import hashlib,itertools,json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def digits(v):return (v//25,(v//5)%5,v%5)
def distance(a,b):return sum(x!=y for x,y in zip(digits(a),digits(b)))
def compare(a,b):
    failures=[]
    for i in range(len(a)):
        for j in range(i+1,len(a)):
            da,db=distance(a[i],a[j]),distance(b[i],b[j])
            if da!=db:failures.append(dict(i=i,j=j,source=[a[i],a[j]],destination=[b[i],b[j]],distances=[da,db]))
    return dict(pairs=len(a)*(len(a)-1)//2,violations=len(failures),first=failures[0] if failures else None)
def main():
    grid=list(range(125));cal=[]
    for perm in itertools.permutations(range(3)):
        out=[]
        for v in grid:
            d=digits(v);q=[(2*d[perm[k]]+k+1)%5 for k in range(3)]
            out.append(25*q[0]+5*q[1]+q[2])
        assert compare(grid,out)['violations']==0
        damaged=out[:];damaged[1]=damaged[0]
        assert compare(grid,damaged)['violations']>0
        cal.append(dict(perm=perm,output=out,negative=compare(grid,damaged)))
    cp=R/'data/corpus.json'
    assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    c=json.loads(cp.read_text())['full'];assert sum(map(len,c.values()))==1036
    records=[]
    for na,sa,nb,sb,n in [('E2',39,'E2',74,32),('E4',57,'E5',58,33),('E4',68,'W4',71,34)]:
        a=c[na][sa:sa+n];b=c[nb][sb:sb+n]
        records.append(dict(window=[na,sa,nb,sb,n],result=compare(a,b)))
    result=dict(corpus_sha256=sha(cp),plan_sha256=sha(P/'PLAN.md'),code_sha256=sha(Path(__file__)),calibration=cal,actual=records)
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(records))
if __name__=='__main__':main()
