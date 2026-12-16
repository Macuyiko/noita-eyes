import hashlib,importlib.util,itertools,json,random,time
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('frozen_assignment',P.parent/'progressive_assignment/engine.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
def preflight():
    rng=random.Random(152900);out=[]
    for i in range(32):
        n=5;rows=[[rng.randrange(n) for _ in range(7)] for _ in range(3)];q=[0]+rng.sample(list(range(1,n)),4);beta=[0]+[rng.randrange(n) for _ in range(2)];S=sorted(rng.sample(range(n),2+i%2));m=1+i%2;data=h.make_data(rows,n);records=[]
        for b in range(n):
            B=beta[:];B[m]=b;Q,cost=h.q_block(data,q,B,S,n);records.append({'b':b,'q':Q,'cost':cost});assert cost==min(h.errors(rows,[0]+list(p),B,S,n) for p in itertools.permutations(range(1,n)))
        out.append({'rows':rows,'q':q,'beta':beta,'S':S,'panel':m,'records':records})
    return out
def main():
    pf=preflight();cases=[];start=time.perf_counter()
    for kind in ('original','conjugate'):
        ip=P.parent/'progressive_assignment'/('0_'+kind+'_input.json');fp=P.parent/'progressive_assignment'/('0_'+kind+'_fit.json');inp=json.loads(ip.read_text());fit=json.loads(fp.read_text());key=fit['selected'];rows=inp['prefixes'];assert sum(map(len,rows))==688;data=h.make_data(rows,83);records=[]
        for m in range(1,9):
            for b in range(83):
                beta=key['beta'][:];beta[m]=b;q,cost=h.q_block(data,key['q'],beta,key['S'],83);assert cost==h.errors(rows,q,beta,key['S'],83)
                if b==key['beta'][m]:assert cost==key['errors']
                records.append({'panel':m,'b':b,'q':q,'cost':cost,'changed_q_coordinates':sum(a!=v for a,v in zip(q,key['q']))})
                if time.perf_counter()-start>600:raise RuntimeError('UNKNOWN_INCOMPLETE_SAFETY_BOUND')
        selected=min(records,key=lambda c:(c['cost'],c['panel'],c['b'],c['q']));cases.append({'kind':kind,'input_sha256':sha(ip),'frozen_fit_sha256':sha(fp),'frozen_key':key,'records':records,'selected':selected,'improving_candidates':sum(r['cost']<key['errors'] for r in records),'best_by_panel':[min(r['cost'] for r in records if r['panel']==m) for m in range(1,9)]})
    out={'status':'COMPLETE_EXACT_SINGLE_BASE_WHOLE_Q_NEIGHBORHOOD','cases':cases,'preflight':pf,'seconds':time.perf_counter()-start,'assignments':sum(len(c['records']) for c in cases),'protocol_sha256':sha(P/'PROTOCOL.md'),'producer_sha256':sha(Path(__file__)),'assignment_helper_sha256':sha(P.parent/'progressive_assignment/engine.py'),'n151_audit_sha256':sha(P.parent/'progressive_assignment/audit.json'),'corpus_sha256':sha(ROOT/'data/corpus.json')};(P/'report.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'seconds':out['seconds'],'assignments':out['assignments'],'cases':[{'kind':c['kind'],'old_cost':c['frozen_key']['errors'],'best_cost':c['selected']['cost'],'best_panel':c['selected']['panel'],'best_b':c['selected']['b'],'changed_q_coordinates':c['selected']['changed_q_coordinates'],'improving_candidates':c['improving_candidates'],'best_by_panel':c['best_by_panel']} for c in cases]},indent=2))
if __name__=='__main__':main()
