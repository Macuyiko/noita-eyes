import collections,hashlib,itertools,json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((P/'result.json').read_text());deps=[R/'data/corpus.json',P.parent/'omission_actual/inputs.json',P/'run.py',P/'PLAN.md']
for key,p in zip(['corpus_sha256','control_sha256','code_sha256','plan_sha256'],deps):assert r[key]==sha(p)
def inverse(last,p):
    occurrences=[];counts={}
    for x in last:occurrences.append((x,counts.get(x,0)));counts[x]=counts.get(x,0)+1
    where={label:i for i,label in enumerate(sorted(occurrences))};out=[];row=p
    for _ in last:out.append(last[row]);row=where[occurrences[row]]
    return tuple(reversed(out))
def forward(text,p):
    n=len(text);order=sorted(range(n),key=lambda i:tuple(text[(i+j)%n] for j in range(n)))
    last=tuple(text[(i-1)%n] for i in order);row=tuple(text[(order[p]+j)%n] for j in range(n))
    return last,row
def inspect(last):
    last=tuple(last);valid=[]
    for p in range(len(last)):
        text=inverse(last,p);col,row=forward(text,p)
        if col==last and row==text:valid.append(p)
    return dict(length=len(last),valid_primaries=valid,invalid_primaries=[p for p in range(len(last)) if p not in valid])
tiny=0
for n in range(1,7):
    for text in itertools.product(range(3),repeat=n):
        col,_=forward(text,0);record=inspect(col);assert record['valid_primaries']==list(range(n))
        assert any(inverse(col,p)==text for p in range(n));tiny+=1
assert tiny==r['tiny_cases']==1092
for plant in r['plants']:
    last=plant['last'];assert inspect(last)==plant['result'] and inverse(last,plant['primary'])==tuple(plant['text'])
    col,row=forward(tuple(plant['text']),plant['primary']);assert col==tuple(last) and row==tuple(plant['text'])
for fixture in r['periodic']:
    assert inspect(fixture['last'])==fixture['result']
    assert all(inverse(fixture['last'],p)==tuple(fixture['text']) for p in fixture['duplicates'])
    assert len(fixture['duplicates'])>1
assert inspect([0,1])['valid_primaries']==[]
c=json.loads(deps[0].read_text())['full'];assert sum(map(len,c.values()))==1036
control=dict(zip(c,json.loads(deps[1].read_text())['control']['rows']))
summary={}
for name,rows in [('actual',c),('control',control)]:
    expected=[(panel,h) for panel in rows for h in [0,1]];assert [(x['panel'],x['h']) for x in r[name]]==expected
    primarychecks=0
    for record in r[name]:
        full=rows[record['panel']];h=record['h'];last=full[h:];assert inspect(last)==record['result'];primarychecks+=len(last)
        expected_readings=[]
        if h:
            for convention,p in [('zero_based',full[0]),('one_based',full[0]-1)]:
                valid=p in record['result']['valid_primaries'];text=inverse(last,p) if valid else None
                expected_readings.append(dict(convention=convention,primary=p,in_range=0<=p<len(last),valid=valid,decoded=list(text) if valid else None,ascii32=''.join(chr(x+32) for x in text) if valid else None))
        assert expected_readings==record['header_readings']
    assert primarychecks==2063
    summary[name]=dict(primary_checks=primarychecks,columns_with_any_valid_primary=sum(bool(x['result']['valid_primaries']) for x in r[name]))
receipt=dict(status='PASS',checker_sha256=sha(Path(__file__)),result_sha256=sha(P/'result.json'),dependencies={str(p.relative_to(R)):sha(p) for p in deps},tiny_cases=tiny,plants=len(r['plants']),summary=summary)
(P/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
