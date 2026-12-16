from pathlib import Path
import collections,hashlib,itertools,json,math,random

P=Path(__file__).resolve().parent;R=P.parent.parent
ENGINE=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
TRAIL=['E5','E1','W1','E2','W2','E3','W3','E4','W4']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def forward(text):
    text=tuple(text);matrix=sorted(text[i:]+text[:i] for i in range(len(text)))
    return tuple(row[-1] for row in matrix),matrix
def inverse_matrix(last):
    rows=[() for _ in last]
    for _ in last:rows=sorted((last[i],)+rows[i] for i in range(len(last)))
    return rows
def inspect(last):
    counts=collections.Counter(last);total=0;before={}
    for c in sorted(counts):before[c]=total;total+=counts[c]
    seen=collections.Counter();lf=[]
    for c in last:lf.append(before[c]+seen[c]);seen[c]+=1
    visited=set();cycles=[]
    for root in range(len(last)):
        if root in visited:continue
        cycle=[];i=root
        while i not in visited:visited.add(i);cycle.append(i);i=lf[i]
        assert i==root;cycles.append(cycle)
    gcd=math.gcd(*counts.values())
    status='UNKNOWN_PERIODIC_COUNTS' if gcd!=1 else ('FORMAT_COMPATIBLE' if len(cycles)==1 else 'INVALID_ALL_PRIMARIES')
    return dict(length=len(last),count_gcd=gcd,lf=lf,cycles=cycles,status=status,
                column_sha256=hashlib.sha256(bytes(last)).hexdigest())
def assemble(rows,order,h):
    column=[];spans=[]
    for name in order:
        start=len(column);column+=rows[name][h:]
        spans.append(dict(panel=name,raw_interval=[h,len(rows[name])],joined_interval=[start,len(column)]))
    return column,spans

def main():
    tiny=0
    for n in range(1,7):
        for column in itertools.product(range(3),repeat=n):
            result=inspect(column);valid=[]
            for primary,text in enumerate(inverse_matrix(column)):
                last,matrix=forward(text)
                if last==column and matrix[primary]==text:valid.append(primary)
            if result['count_gcd']==1:assert bool(valid)==(result['status']=='FORMAT_COMPATIBLE')
            tiny+=1
    assert tiny==1092
    periodic=[]
    for text in [(0,)*6,(0,1,2,0,1,2)]:
        last,matrix=forward(text);record=inspect(last);assert record['status']=='UNKNOWN_PERIODIC_COUNTS'
        periodic.append(dict(text=text,last=last,result=record))
    assert inspect([0,1])['status']=='INVALID_ALL_PRIMARIES'
    rng=random.Random(315001);plants=[]
    for n in [1036,1027]:
        text=[0]+list(range(1,83))+[rng.randrange(1,83) for _ in range(n-83)]
        last,matrix=forward(text);primary=matrix.index(tuple(text));record=inspect(last)
        assert record['status']=='FORMAT_COMPATIBLE' and record['count_gcd']==1
        row=primary;out=[]
        for _ in last:out.append(last[row]);row=record['lf'][row]
        assert list(reversed(out))==text
        plants.append(dict(text=text,last=last,primary=primary,result=record,
                           input_sha256=hashlib.sha256(bytes(text)).hexdigest()))
    cp=R/'data/corpus.json';rows=json.loads(cp.read_text())['full'];assert list(rows)==ENGINE and sum(map(len,rows.values()))==1036
    controlp=R/'experiments/omission_actual/inputs.json';controljson=json.loads(controlp.read_text())
    assert next(c['full'] for c in controljson['cases'] if c['name']=='actual')==list(rows.values())
    control=dict(zip(rows,next(c['full'] for c in controljson['cases'] if c['name']=='control')))
    paths=[cp,controlp,P/'PLAN.md',Path(__file__),R/'experiments/marker_trail/result.json']
    # Resolve the exact archived trail receipt via the ledger, not a guessed path.
    import csv
    entries=list(csv.DictReader((R/'ledger.csv').open(encoding='utf-8-sig',newline='')))
    trail_report=R/next(x['evidence'] for x in entries if x['id']=='N248')
    paths[-1]=trail_report.parent/'result.json';assert paths[-1].exists()
    result=dict(hashes={str(p.relative_to(R)):sha(p) for p in paths},tiny_columns=tiny,
                periodic=periodic,plants=plants,actual=[],control=[])
    for name,data in [('actual',rows),('control',control)]:
        for ordername,order in [('engine',ENGINE),('trail',TRAIL)]:
            for h in [0,1]:
                column,spans=assemble(data,order,h);record=inspect(column)
                result[name].append(dict(order_name=ordername,order=order,h=h,spans=spans,result=record))
                print(name,ordername,h,record['status'],[len(c) for c in record['cycles']],flush=True)
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
