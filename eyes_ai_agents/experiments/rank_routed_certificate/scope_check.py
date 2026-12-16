import hashlib
import importlib.util
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
spec=importlib.util.spec_from_file_location('independent_certificate',HERE/'audit.py'); V=importlib.util.module_from_spec(spec); spec.loader.exec_module(V)

def main():
    original=json.loads((HERE/'result.json').read_bytes()); reduced=json.loads((HERE/'reduced_certificate.json').read_bytes())
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; rows=[full[n] for n in V.A.NAMES]
    old=original['model']; oldnames=[tuple(v) for v in old['variables']]; cases=[]
    for start in range(3):
        model=V.A.system(rows,start,0,V.A.WORDS[:2]); names={tuple(v):j for j,v in enumerate(model['variables'])}
        def signature(e,metadata): return tuple(sorted(tuple(metadata[v]) for v in e['variables'])),e['rhs']
        lookup={signature(e,model['variables']):j for j,e in enumerate(model['equations'])}; mapping={}
        missing=[]
        for j in reduced['source_xor_rows']:
            key=signature(old['equations'][j],old['variables'])
            if key not in lookup: missing.append(j)
            else: mapping[j]=lookup[key]
        if missing:
            cases.append(dict(start=start,status='NOT_REUSABLE',missing_rows=missing)); continue
        steps=[]
        for step in reduced['proof']['steps']:
            terms=set()
            for j in step['terms']:
                k=mapping[j]
                if k in terms: terms.remove(k)
                else: terms.add(k)
            steps.append(dict(kind='xor_alias',variables=sorted(names[oldnames[v]] for v in step['variables']),
                              rhs=step['rhs'],terms=sorted(terms),row=len(model['equations'])+len(steps)))
        base=V.integers(rows,V.A.WORDS[:2],model,start)[:1]; assert base[0]['coordinates'][1:]==[2,47,2,82]
        proof=dict(status='UNSAT',kind='integer',integer_combination=0,original_xors=len(model['equations']),integer_combinations=1,steps=steps,rounds=1)
        final=V.verify(model,base,proof)
        cases.append(dict(start=start,status='CERTIFIED',word_hypotheses=[0,1],model=model,integers=base,proof=proof,final_contradiction=final))
    report=dict(cases=cases,certificate_translation_only=True,no_new_search=True,
                original_receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
                reduced_certificate_sha256=hashlib.sha256((HERE/'reduced_certificate.json').read_bytes()).hexdigest(),
                scope_plan_sha256=hashlib.sha256((HERE/'SCOPE_CHECK.md').read_bytes()).hexdigest(),
                scope_code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'scope_check.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps([dict(start=c['start'],status=c['status'],source_rows=c.get('proof',{}).get('original_xors'),final=c.get('final_contradiction')) for c in cases]))

if __name__=='__main__': main()
