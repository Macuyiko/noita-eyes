import hashlib,importlib.util,json
from collections import Counter
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('counter_language',P.parent/'homophonic_language/check.py');cm=importlib.util.module_from_spec(spec);spec.loader.exec_module(cm)
def decode(rows,C,F):
    out=[]
    for row in rows:
        previous=None;plain=[]
        for value in row:
            available=list(C)
            if previous is not None:available.remove(previous)
            plain.append(F[available.index(value)]);previous=value
        out.append(plain)
    return out
def main():
    data=json.loads((P/'inputs.json').read_text());processes=json.loads((P/'processes.json').read_text());model=cm.ScalarModel('en_letters')
    sources=json.loads((P.parent/'keyed_previous_omission/sources.json').read_text());plant=sources['sources']['en_letters'][0]
    names=data['names'];records=[]
    for case in data['cases']:
        name=case['name'];execution=json.loads((P/(name+'.execution.json')).read_text());assert execution['returncode']==0 and not execution['timeout_killed_reaped']
        fit=json.loads((P/(name+'.fit.json')).read_text());assert fit['status']=='HEURISTIC_CANDIDATE' and len(fit['profiles'])==16
        full=plant['raw'] if name=='retained_plant' else case['full'];profiles=fit['profiles']
        selected=max(range(16),key=lambda i:profiles[i]['score']['total']);assert selected==fit['selected_profile']
        for key in profiles:
            plain=decode(full,key['C'],key['F']);prefix=[''.join(model.alphabet[x] for x in a[:2*len(a)//3]) for a in plain]
            check=model.score(prefix)
            assert abs(check['total']-key['score']['total'])<1e-6
        key=profiles[selected];plain=decode(full,key['C'],key['F'])
        prefix=[''.join(model.alphabet[x] for x in a[:2*len(a)//3]) for a in plain]
        suffix=[''.join(model.alphabet[x] for x in a[2*len(a)//3:]) for a in plain]
        item=dict(name=name,selected_profile=selected,C=key['C'],F=key['F'],training=model.score(prefix),reserve=model.score(suffix),
                  plaintext={n:''.join(model.alphabet[x] for x in a) for n,a in zip(names,plain)},fit_sha256=sha(P/(name+'.fit.json')))
        if name=='retained_plant':
            item['training_correct']=sum(x==y for a,b in zip(plain,plant['plain']) for x,y in zip(a[:2*len(a)//3],b[:2*len(a)//3]))
            item['reserve_correct']=sum(x==y for a,b in zip(plain,plant['plain']) for x,y in zip(a[2*len(a)//3:],b[2*len(a)//3:]))
        records.append(item)
    out=dict(records=records,inputs_sha256=sha(P/'inputs.json'),processes_sha256=sha(P/'processes.json'),
             code_sha256=sha(Path(__file__)),counter_scorer_sha256=sha(P.parent/'homophonic_language/check.py'))
    (P/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
    for x in records:
        print(x['name'],x['training']['total'],x['reserve']['total'],x.get('reserve_correct'))
        if x['name'] in ['actual','control']:
            for n,s in x['plaintext'].items():print(n,s)
if __name__=='__main__':main()
