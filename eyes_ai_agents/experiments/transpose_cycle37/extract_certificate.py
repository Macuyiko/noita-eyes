import hashlib,importlib.util,json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
helper=P.parent/'transpose_circle/run.py';prior=P.parent/'transpose_circle/result.json'
old=json.loads(prior.read_text());assert sha(helper)==old['code_sha256']
spec=importlib.util.spec_from_file_location('local_validated_hungarian',helper);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
records=[]
for item in old['actual']:
    cert=next(x for x in item['fit']['certificates'] if x['lam']==2);w=item['fit']['weights'];u=cert['u'];v=cert['v']
    allowed=[[u[a]+v[b]==(2 if a==b else w[a][b]) for b in range(83)] for a in range(83)]
    matrix=[[int(a!=b) if allowed[a][b] else 1000 for b in range(83)] for a in range(83)]
    bound=module.hungarian(matrix);assert all(allowed[a][bound['assignment'][a]] for a in range(83))
    records.append(dict(h=item['h'],certificate=bound,minimum_holes=bound['cost'],excluded37=bound['cost']>46))
result=dict(prior_sha256=sha(prior),helper_sha256=sha(helper),code_sha256=sha(Path(__file__)),protocol_sha256=sha(P/'AUDIT_EXTENSION.md'),records=records)
(P/'cover_certificate.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps([dict(h=x['h'],minimum_holes=x['minimum_holes'],excluded37=x['excluded37']) for x in records]))
