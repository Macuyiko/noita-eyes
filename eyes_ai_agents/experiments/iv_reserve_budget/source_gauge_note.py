"""Post-freeze explanatory diagnostic; no source/actual fitting or rescue."""
import gzip,hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
src=json.loads((P/'inputs.json').read_text());audit=json.loads((P/'audit.json').read_text());assert audit['status']=='PASS_IV_RESERVE_BUDGET_AUDIT';records=[]
for j in (2,3):
    v=src['source_views'][j];p=P/(v['name']+'.json.gz')
    with gzip.open(p,'rt',encoding='utf8') as f:r=json.load(f)
    C=src['sources'][1]['C'];labels=r['problem']['labels'];original=[C.index(x if j==2 else v['pi'].index(x))-1 for x in labels];offset=original[r['search']['anchor']];q=[(x-offset)%82 for x in original];selected=r['search']['q'];deltas=[sorted({(b-a)%82 for a,b in zip(q,selected) if a%2==par}) for par in (0,1)];assert all(len(ds)==1 and ds[0]%2==0 for ds in deltas)
    supplied=sorted((s-1-offset)%82 for s in src['sources'][1]['S']);transported=sorted((s+deltas[s%2][0])%82 for s in supplied);assert transported==r['search']['support']
    records.append({'name':v['name'],'even_shift':deltas[0][0],'odd_shift':deltas[1][0],'selected_q_and_support_are_independent_parity_rotations_of_truth':True,'artifact_sha256':sha(p)})
out={'timing':'POSTFREEZE explanatory key-gauge diagnostic, not source selection/gate repair or target evidence','records':records,'audit_sha256':sha(P/'audit.json'),'inputs_sha256':sha(P/'inputs.json'),'producer_sha256':sha(P/'source_gauge_note.py')};(P/'source_gauge_note.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
