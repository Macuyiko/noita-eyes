import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((P/'result.json').read_text())
for field,p in [('corpus_sha256',R/'data/corpus.json'),('plan_sha256',P/'PLAN.md'),('code_sha256',P/'run.py')]:assert r[field]==sha(p)
def string(v):
    text=''
    while v:text=str(v%5)+text;v//=5
    return text.rjust(3,'0')
def check(a,b):
    errors=[]
    for i in range(len(a)):
        for j in range(i+1,len(a)):
            source=[a[i],a[j]];dest=[b[i],b[j]]
            distances=[sum(string(pair[0])[k]!=string(pair[1])[k] for k in range(3)) for pair in [source,dest]]
            if distances[0]!=distances[1]:errors.append(dict(i=i,j=j,source=source,destination=dest,distances=distances))
    return dict(pairs=len(a)*(len(a)-1)//2,violations=len(errors),first=errors[0] if errors else None)
assert len(r['calibration'])==6 and len({tuple(x['perm']) for x in r['calibration']})==6
for entry in r['calibration']:
    output=[]
    for v in range(125):
        text=string(v);mapped=''.join(str((2*int(text[axis])+k+1)%5) for k,axis in enumerate(entry['perm']))
        output.append(int(mapped,5))
    assert output==entry['output'] and len(set(output))==125
    assert check(list(range(125)),output)['violations']==0
    output[1]=output[0]
    assert check(list(range(125)),output)==entry['negative']
c=json.loads((R/'data/corpus.json').read_text())['full'];assert sum(map(len,c.values()))==1036
expected=[['E2',39,'E2',74,32],['E4',57,'E5',58,33],['E4',68,'W4',71,34]]
assert [entry['window'] for entry in r['actual']]==expected
for entry in r['actual']:
    na,sa,nb,sb,n=entry['window'];assert check(c[na][sa:sa+n],c[nb][sb:sb+n])==entry['result']
receipt=dict(status='PASS',checker_sha256=sha(Path(__file__)),result_sha256=sha(P/'result.json'),dependencies={str(p.relative_to(R)):sha(p) for p in [R/'data/corpus.json',P/'PLAN.md',P/'run.py']},violations=[x['result']['violations'] for x in r['actual']])
(P/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
