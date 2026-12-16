import copy,hashlib,importlib.util,itertools,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('independent_assignment',P.parent/'progressive_assignment/check.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
def order(x):return (x['cost'],x['remove'] is not None,-1 if x['remove'] is None else x['remove'],-1 if x['add'] is None else x['add'],x['q'])
def verify(c,rows):
    key=c['frozen_key'];h.state(key,rows,83);S=key['S'];expected=[(None,None)]+[(a,b) for a in S for b in range(83) if b not in S];assert [(x['remove'],x['add']) for x in c['records']]==expected;duals=[]
    for x,(a,b) in zip(c['records'],expected):
        T=S[:] if a is None else sorted([v for v in S if v!=a]+[b]);assert x['S']==T;M=h.matrix(rows,key['beta'],T,83);duals.append(h.dual_certificate(M,x['q'],x['cost']));assert x['cost']==h.cost(rows,x['q'],key['beta'],set(T),83) and x['changed_q_coordinates']==sum(a!=b for a,b in zip(x['q'],key['q']))
    assert c['records'][0]['cost']==key['errors'] and c['selected']==min(c['records'],key=order) and c['improving_exchanges']==sum(x['cost']<key['errors'] for x in c['records'][1:]);return duals
def main():
    r=json.loads((P/'report.json').read_text());assert r['status']=='COMPLETE_FIXED_BETA_Q_SUPPORT_ONE_EXCHANGE' and r['producer_sha256']==sha(P/'run.py') and r['protocol_sha256']==sha(P/'PROTOCOL.md') and r['assignment_helper_sha256']==sha(P.parent/'progressive_assignment/engine.py') and r['n153_audit_sha256']==sha(P.parent/'progressive_joint_recovery/audit.json') and r['corpus_sha256']==sha(ROOT/'data/corpus.json') and r['assignments']==3396 and r['seconds']<600;tinycount=0
    assert len(r['preflight'])==32
    for case in r['preflight']:
        S=case['key']['S'];pairs=[(None,None)]+[(a,b) for a in S for b in range(5) if b not in S];assert [(x['remove'],x['add']) for x in case['records']]==pairs
        for x,(a,b) in zip(case['records'],pairs):
            T=S[:] if a is None else sorted([v for v in S if v!=a]+[b]);assert x['S']==T;values=[h.cost(case['rows'],[0]+list(p),case['key']['beta'],set(T),5) for p in itertools.permutations(range(1,5))];assert x['cost']==min(values)==h.cost(case['rows'],x['q'],case['key']['beta'],set(T),5);tinycount+=len(values)
    artifact={};summary=[];rows_all=[];assert len(r['cases'])==2
    for c,kind in zip(r['cases'],('original','conjugate')):
        assert c['kind']==kind;ip=P.parent/'progressive_joint_recovery'/('0_'+kind+'_input.json');fp=P.parent/'progressive_joint_recovery'/('0_'+kind+'_fit.json');assert c['input_sha256']==sha(ip) and c['frozen_fit_sha256']==sha(fp) and c['frozen_key']==json.loads(fp.read_text())['selected'];rows=json.loads(ip.read_text())['prefixes'];assert sum(map(len,rows))==688;rows_all.append(rows);artifact[kind]=verify(c,rows);selected=c['selected'];summary.append({'kind':kind,'old_cost':c['frozen_key']['errors'],'minimum_cost':selected['cost'],'remove':selected['remove'],'add':selected['add'],'changed_q_coordinates':selected['changed_q_coordinates'],'improving_exchanges':c['improving_exchanges'],'assignments':len(c['records'])})
    assert [(x['old_cost'],x['minimum_cost']) for x in summary]==[(86,83),(95,88)];damages=0
    for mode in range(3):
        bad=copy.deepcopy(r['cases'][0])
        if mode==0:bad['records'][0]['cost']+=1
        elif mode==1:bad['records'][0]['q'][0],bad['records'][0]['q'][1]=bad['records'][0]['q'][1],bad['records'][0]['q'][0]
        else:bad['records'].pop()
        try:verify(bad,rows_all[0])
        except AssertionError:damages+=1
    assert damages==3;(P/'dual_certificates.json').write_text(json.dumps(artifact,indent=2)+'\n');out={'status':'PASS_EXACT_Q_SUPPORT_EXCHANGE_IMPROVEMENTS','summary':summary,'assignment_optima_checked':3396,'dual_inequalities':3396*82*82,'tiny_assignment_oracles':tinycount,'damage_cases':damages,'report_sha256':sha(P/'report.json'),'checker_sha256':sha(Path(__file__)),'independent_assignment_checker_sha256':sha(P.parent/'progressive_assignment/check.py'),'dual_certificates_sha256':sha(P/'dual_certificates.json'),'scope':'Exact fixed-beta whole-q/single-support-exchange minima at exposed N153keys; not fresh recovery, iterative method convergence, cipher identification or actual Eyes fit.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
