import copy,hashlib,importlib.util,itertools,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('independent_assignment',P.parent/'progressive_assignment/check.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
def verify_case(c,rows):
    key=c['frozen_key'];h.state(key,rows,83);records=c['records'];assert [(x['panel'],x['b']) for x in records]==[(m,b) for m in range(1,9) for b in range(83)];duals=[]
    for x in records:
        beta=key['beta'][:];beta[x['panel']]=x['b'];M=h.matrix(rows,beta,key['S'],83);duals.append(h.dual_certificate(M,x['q'],x['cost']));assert x['changed_q_coordinates']==sum(a!=b for a,b in zip(x['q'],key['q'])) and x['cost']==h.cost(rows,x['q'],beta,set(key['S']),83)
        if x['b']==key['beta'][x['panel']]:assert x['cost']==key['errors']
    assert c['selected']==min(records,key=lambda x:(x['cost'],x['panel'],x['b'],x['q'])) and c['improving_candidates']==sum(x['cost']<key['errors'] for x in records) and c['best_by_panel']==[min(x['cost'] for x in records if x['panel']==m) for m in range(1,9)]
    return duals
def main():
    r=json.loads((P/'report.json').read_text());assert r['status']=='COMPLETE_EXACT_SINGLE_BASE_WHOLE_Q_NEIGHBORHOOD' and r['producer_sha256']==sha(P/'run.py') and r['protocol_sha256']==sha(P/'PROTOCOL.md') and r['assignment_helper_sha256']==sha(P.parent/'progressive_assignment/engine.py') and r['n151_audit_sha256']==sha(P.parent/'progressive_assignment/audit.json') and r['corpus_sha256']==sha(ROOT/'data/corpus.json') and r['assignments']==1328 and r['seconds']<600
    assert len(r['preflight'])==32
    for tiny in r['preflight']:
        assert [x['b'] for x in tiny['records']]==list(range(5))
        for x in tiny['records']:
            beta=tiny['beta'][:];beta[tiny['panel']]=x['b'];minimum=min(h.cost(tiny['rows'],[0]+list(p),beta,set(tiny['S']),5) for p in itertools.permutations(range(1,5)));assert minimum==x['cost']==h.cost(tiny['rows'],x['q'],beta,set(tiny['S']),5)
    artifact={};summary=[];rows_all=[]
    for c,kind in zip(r['cases'],('original','conjugate')):
        assert c['kind']==kind;ip=P.parent/'progressive_assignment'/('0_'+kind+'_input.json');fp=P.parent/'progressive_assignment'/('0_'+kind+'_fit.json');assert c['input_sha256']==sha(ip) and c['frozen_fit_sha256']==sha(fp) and c['frozen_key']==json.loads(fp.read_text())['selected'];rows=json.loads(ip.read_text())['prefixes'];rows_all.append(rows);assert sum(map(len,rows))==688;artifact[kind]=verify_case(c,rows);summary.append({'kind':kind,'old_cost':c['frozen_key']['errors'],'best_cost':c['selected']['cost'],'panel':c['selected']['panel'],'base':c['selected']['b'],'changed_q_coordinates':c['selected']['changed_q_coordinates'],'improving_candidates':c['improving_candidates']})
    assert len(r['cases'])==2 and [(x['old_cost'],x['best_cost']) for x in summary]==[(108,105),(107,103)];damages=0
    for mode in range(3):
        bad=copy.deepcopy(r['cases'][0])
        if mode==0:bad['records'][0]['cost']+=1
        elif mode==1:bad['records'][0]['q'][0],bad['records'][0]['q'][1]=bad['records'][0]['q'][1],bad['records'][0]['q'][0]
        else:bad['records'].pop()
        try:verify_case(bad,rows_all[0])
        except AssertionError:damages+=1
    assert damages==3;(P/'dual_certificates.json').write_text(json.dumps(artifact,indent=2)+'\n');out={'status':'PASS_EXACT_JOINT_PHASE_NEIGHBORHOOD_IMPROVEMENTS','summary':summary,'assignment_optima_checked':1328,'dual_inequalities':1328*82*82,'tiny_q_phase_oracles':32*5*24,'damage_cases':damages,'report_sha256':sha(P/'report.json'),'checker_sha256':sha(Path(__file__)),'independent_assignment_checker_sha256':sha(P.parent/'progressive_assignment/check.py'),'dual_certificates_sha256':sha(P/'dual_certificates.json'),'scope':'Exact fixed-S whole-q/one-beta neighborhood at two exposed synthetic keys; not fresh recovery, descent convergence, historical key or actual Eyes fit.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
