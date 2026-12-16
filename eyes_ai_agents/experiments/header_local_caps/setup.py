"""Copy reviewed small N180 experiment with explicit bounded replacements."""
import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;BASE=P.parent/'header_rank_sat'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    assert not (P/'copy_map.json').exists();records=[]
    files=('encoding.py','worker.py','process.py','hard_smoke.py','process_smoke.py','preflight.py','prepare.py','run.py','check.py')
    for name in files:
        source=BASE/name;text=source.read_text();original=text;changes=[]
        def replace(old,new,count=1):
            nonlocal text
            assert text.count(old)==count,(name,old,text.count(old));text=text.replace(old,new);changes.append({'old':old,'new':new,'count':count})
        if name=='encoding.py':replace('atmost(U,cap);clauses.append([Q[0][0]])','atmost(U,cap)\n    for xs in B:atmost(xs,cap)\n    clauses.append([Q[0][0]])')
        if name=='prepare.py':
            for a,b in (('180001','181001'),('180101','181101'),('180501','181501')):replace(a,b,2 if a=='180001' else 1)
            replace("P/'PROTOCOL.md',P/'encoding.py'","P/'setup.py',P/'copy_map.json',P.parent/'header_rank_sat/audit.json',P/'PROTOCOL.md',P/'encoding.py'")
        if name=='preflight.py':
            replace("assert pysat.__version__=='1.9.dev17' and sha(P/'encoding.py')==sha(P.parent/'header_rank_phase/encoding.py')", "assert pysat.__version__=='1.9.dev17'")
            replace("counterchecks=0","counterchecks=0;newhashes=[]")
            replace("assert hashlib.sha256(dimacs(ctx)).hexdigest()==c['cnf_sha256']","newhashes.append({'n':c['n'],'j':c['j'],'cnf_sha256':hashlib.sha256(dimacs(ctx)).hexdigest()})")
            replace("'status':'PASS_MINISAT_HEADER_PREFLIGHT'","'status':'PASS_LOCAL_COUNTER_PREFLIGHT','new_schema_hashes':newhashes")
        if name=='run.py':replace('PASS_MINISAT_HEADER_INPUT_AUDIT','PASS_LOCAL_COUNTER_INPUT_AUDIT')
        if name=='check.py':
            replace('out,state,top=counter(U,cap,top);clauses.extend(out);cs.append((U,state));clauses.append([Q[0][0]])','out,state,top=counter(U,cap,top);clauses.extend(out);cs.append((U,state))\n    for bs in B:\n        out,state,top=counter(bs,cap,top);clauses.extend(out);cs.append((bs,state))\n    clauses.append([Q[0][0]])')
            replace("assert sha(P/'encoding.py')==sha(P.parent/'header_rank_phase/encoding.py') and (s['n'],s['cap'],s['seconds'])==(83,37,90)","assert (s['n'],s['cap'],s['seconds'])==(83,37,90)\n    mapping=json.loads((P/'copy_map.json').read_text())\n    for item in mapping['files']:\n        assert sha(P/item['name'])==item['result_sha256'] and sha(P.parent/'header_rank_sat'/item['name'])==item['source_sha256']")
            replace('PASS_MINISAT_HEADER_PREFLIGHT','PASS_LOCAL_COUNTER_PREFLIGHT')
            replace("for c in tiny:assert oracle(c['rows'],c['n'],c['cap'])==c['sat'] and hashlib.sha256(text(reference(c['rows'],c['n'],c['cap']))).hexdigest()==c['cnf_sha256']","assert len(pre['new_schema_hashes'])==len(tiny)\n    for c,new in zip(tiny,pre['new_schema_hashes']):assert oracle(c['rows'],c['n'],c['cap'])==c['sat'] and (new['n'],new['j'])==(c['n'],c['j']) and hashlib.sha256(text(reference(c['rows'],c['n'],c['cap']))).hexdigest()==new['cnf_sha256']")
            for a,b,count in (('180001','181001',2),('180101','181101',1),('180501','181501',1)):replace(a,b,count)
            replace('PASS_MINISAT_HEADER_INPUT_AUDIT','PASS_LOCAL_COUNTER_INPUT_AUDIT')
            replace('PASS_MINISAT_HEADER_DECISION_AUDIT','PASS_LOCAL_COUNTER_DECISION_AUDIT')
        target=P/name
        if not changes:target.write_bytes(source.read_bytes())
        else:target.write_text(text,encoding='utf8')
        records.append({'name':name,'source_sha256':sha(source),'result_sha256':sha(target),'replacements':changes})
    out={'base':'experiments/header_rank_sat','files':records,'setup_sha256':sha(Path(__file__))};(P/'copy_map.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'files':len(records),'modified':[r['name'] for r in records if r['replacements']],'byte_identical':[r['name'] for r in records if not r['replacements']]}))
if __name__=='__main__':main()
