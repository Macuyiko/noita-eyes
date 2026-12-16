import hashlib,itertools,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def forward(text):
    text=tuple(text);rows=sorted(text[i:]+text[:i] for i in range(len(text)))
    return tuple(row[-1] for row in rows),rows
def inverse_rows(last):
    rows=[() for _ in last]
    for _ in last:rows=sorted((last[i],)+rows[i] for i in range(len(last)))
    return rows
def inspect(last):
    last=tuple(last);rows=inverse_rows(last);valid=[]
    for p,text in enumerate(rows):
        col,rotations=forward(text)
        if col==last and rotations[p]==text:valid.append(p)
    return dict(length=len(last),valid_primaries=valid,invalid_primaries=[p for p in range(len(last)) if p not in valid])
def cases(c):
    output=[]
    for name,full in c.items():
        for h in [0,1]:
            last=full[h:];record=inspect(last);headers=[]
            if h:
                rows=inverse_rows(last)
                for convention,p in [('zero_based',full[0]),('one_based',full[0]-1)]:
                    valid=p in record['valid_primaries'];headers.append(dict(convention=convention,primary=p,in_range=0<=p<len(last),valid=valid,decoded=list(rows[p]) if valid else None,ascii32=''.join(chr(x+32) for x in rows[p]) if valid else None))
            output.append(dict(panel=name,h=h,result=record,header_readings=headers))
    return output
def main():
    tiny=0
    for length in range(1,7):
        for text in itertools.product(range(3),repeat=length):
            last,rows=forward(text);p=rows.index(text);decoded=inverse_rows(last);assert decoded[p]==text
            assert inspect(last)['valid_primaries']==list(range(length));tiny+=1
    periodic=[]
    for text in [(0,)*6,(0,1,2,0,1,2)]:
        last,rows=forward(text);record=inspect(last);assert record['valid_primaries']==list(range(6))
        duplicate=[i for i,row in enumerate(rows) if row==text];assert len(duplicate)>1 and inverse_rows(last)[duplicate[-1]]==text
        periodic.append(dict(text=list(text),last=list(last),duplicates=duplicate,result=record))
    assert inspect([0,1])['valid_primaries']==[]
    cp=R/'data/corpus.json';assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    c=json.loads(cp.read_text())['full'];assert sum(map(len,c.values()))==1036
    rng=random.Random(260001);plants=[]
    for name,full in c.items():
        for h in [0,1]:
            text=tuple(rng.randrange(83) for _ in range(len(full)-h));last,rows=forward(text);p=rows.index(text);record=inspect(last);assert p in record['valid_primaries'] and inverse_rows(last)[p]==text
            plants.append(dict(panel=name,h=h,text=list(text),last=list(last),primary=p,result=record))
    controlpath=P.parent/'omission_actual/inputs.json';control=dict(zip(c,json.loads(controlpath.read_text())['control']['rows']))
    result=dict(corpus_sha256=sha(cp),control_sha256=sha(controlpath),code_sha256=sha(Path(__file__)),plan_sha256=sha(P/'PLAN.md'),tiny_cases=tiny,periodic=periodic,plants=plants,actual=cases(c),control=cases(control))
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps([dict(panel=x['panel'],h=x['h'],valid_rows=len(x['result']['valid_primaries']),header_valid=[v['valid'] for v in x['header_readings']]) for x in result['actual']]))
if __name__=='__main__':main()
