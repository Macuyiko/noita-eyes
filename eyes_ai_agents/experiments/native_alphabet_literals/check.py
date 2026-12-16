import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
r=json.loads((P/'result.json').read_text());deps=[R/'data/corpus.json',P/'run.py',P/'PLAN.md']
for key,p in zip(['corpus_sha256','code_sha256','plan_sha256'],deps):assert r[key]==sha(p.read_bytes())
assert sum(map(len,json.loads(deps[0].read_text())['full'].values()))==1036
def candidates(data):
    result=[];offset=0
    for part in data.split(b'\0'):
        if offset>0 and offset+len(part)<len(data) and 26<=len(part)<=95 and all(32<=x<=126 for x in part) and len(set(part))==len(part):result.append(dict(offset=offset,text=part.decode('ascii'),length=len(part)))
        offset+=len(part)+1
    return result
for alphabet in [b'ABCDEFGHIJKLMNOPQRSTUVWXYZ',bytes(range(32,115))]:
    assert candidates(b'\0'+alphabet+b'\0')==[dict(offset=1,text=alphabet.decode(),length=len(alphabet))]
    assert not candidates(b'zz'+alphabet+b'\0')
assert not candidates(b'\0'+b'A'*40+b'\0')
for record in r['records']:
    path=Path(record['path']);deps.append(path);data=path.read_bytes();assert sha(data)==record['sha256'] and len(data)==record['bytes']
    pe=int.from_bytes(data[60:64],'little');assert data[pe:pe+4]==b'PE\0\0';count=int.from_bytes(data[pe+6:pe+8],'little');optional=int.from_bytes(data[pe+20:pe+22],'little');start=pe+24+optional;sections=[]
    for i in range(count):
        at=start+40*i;name=data[at:at+8].rstrip(b'\0').decode();fields=[int.from_bytes(data[at+j:at+j+4],'little') for j in [8,12,16,20,36]]
        vs,va,rs,ro,flags=fields;sections.append(dict(name=name,raw_start=ro,raw_size=rs,virtual_address=va,virtual_size=vs,flags=flags))
    assert sections==record['sections'];expected=candidates(data)
    for row in expected:
        offset=row['offset'];row['sections']=[s['name'] for s in sections if s['raw_start']<=offset<s['raw_start']+s['raw_size']];row['context_hex']=data[max(0,offset-16):offset+row['length']+17].hex()
    assert expected==record['candidates'] and [x for x in expected if x['length']==83]==record['exact83']
receipt=dict(status='PASS',checker_sha256=sha(Path(__file__).read_bytes()),result_sha256=sha((P/'result.json').read_bytes()),dependencies={str(p):sha(p.read_bytes()) for p in deps},candidate_lengths=[[x['length'] for x in record['candidates']] for record in r['records']],exact83=sum(len(record['exact83']) for record in r['records']))
(P/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items() if k!='dependencies'}))
