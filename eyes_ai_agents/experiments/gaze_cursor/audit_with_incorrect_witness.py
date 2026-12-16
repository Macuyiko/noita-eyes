import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
o=json.loads((P/'result.json').read_text());full=json.loads((R/'data/corpus.json').read_text())['full']
for key,path in [('corpus_sha256',R/'data/corpus.json'),('code_sha256',P/'triage.py'),('plan_sha256',P/'PLAN.md')]:assert o[key]==sha(path)
total=0;witnesses={}
for n,a in full.items():
    digits=[]
    for i in range(1,len(a)):
        value=a[i];s=''
        for _ in range(3):s=str(value%5)+s;value//=5
        digits.extend((int(ch),[i,j])for j,ch in enumerate(s))
    # Prefix-sum differences replace the producer's cursor/reset simulation.
    px=[0];py=[0]
    for value,source in digits:
        px.append(px[-1]+int(value==2)-int(value==4))
        py.append(py[-1]+int(value==3)-int(value==1))
    previous_zero=0;independent={'continuous':[],'reset':[]}
    for i,(value,source)in enumerate(digits):
        if value!=0:continue
        independent['continuous'].append(dict(x=px[i+1],y=py[i+1],source=source))
        independent['reset'].append(dict(x=px[i+1]-px[previous_zero],y=py[i+1]-py[previous_zero],source=source))
        previous_zero=i+1
    total+=len(independent['continuous'])
    for mode,selections in independent.items():
        saved=o['results'][mode]['panels'][n]
        assert selections==saved['selections']
        assert [5*(q['y']%5)+q['x']%5 for q in selections]==saved['mod5']
        start=0
        while start<len(selections):
            end=start+1
            while end<len(selections)and(selections[end]['x'],selections[end]['y'])==(selections[start]['x'],selections[start]['y']):end+=1
            if mode not in witnesses or end-start>witnesses[mode]['run_length']:
                witnesses[mode]=dict(panel=n,run_length=end-start,selection_interval=[start,end],
                    coordinate_system='Selection interval is decoded-output index; sources are canonical [trigram,digit] pairs',
                    coordinate=[selections[start]['x'],selections[start]['y']],
                    sources=[q['source']for q in selections[start:end]])
            start=end
assert total==768 and witnesses['continuous']['run_length']==6 and witnesses['reset']['run_length']==5
all_e2=''.join(str(v//25)+str((v//5)%5)+str(v%5)for v in full['E2'])
assert all_e2[230:238]=='00130000'
report=dict(status='PASS',scope='Independent prefix-sum/difference replay of all768 selected coordinates in both policies; exact repeated-cell witnesses, no language fit or family exclusion',
    witnesses=witnesses,raw_command_witness=dict(panel='E2',flattened_glyph_interval=[230,238],digits='00130000',
        coordinates='Flattened glyph positions are 3*canonical header-inclusive trigram index + digit index, NOT physical rows'),
    result_sha256=sha(P/'result.json'),audit_code_sha256=sha(Path(__file__)))
(P/'audit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
