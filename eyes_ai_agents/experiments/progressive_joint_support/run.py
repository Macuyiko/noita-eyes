import hashlib,importlib.util,itertools,json,random,time
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('assignment_blocks',P.parent/'progressive_assignment/engine.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
def candidates(S,n):
    yield None,None,S[:]
    for a in S:
        for b in range(n):
            if b not in S:yield a,b,sorted(v for v in S if v!=a)+[b]
def order(r):return (r['cost'],r['remove'] is not None,-1 if r['remove'] is None else r['remove'],-1 if r['add'] is None else r['add'],r['q'])
def scan(rows,key,n):
    data=h.make_data(rows,n);out=[]
    for a,b,S in candidates(key['S'],n):
        S=sorted(S);q,cost=h.q_block(data,key['q'],key['beta'],S,n);out.append({'remove':a,'add':b,'S':S,'q':q,'cost':cost,'changed_q_coordinates':sum(x!=y for x,y in zip(q,key['q']))})
    return out
def preflight():
    rng=random.Random(154900);out=[]
    for i in range(32):
        rows=[[rng.randrange(5) for _ in range(7)] for _ in range(3)];key={'q':[0]+rng.sample(list(range(1,5)),4),'beta':[0]+[rng.randrange(5) for _ in range(2)],'S':sorted(rng.sample(range(5),1+i%4))};records=scan(rows,key,5)
        for x in records:assert x['cost']==min(h.errors(rows,[0]+list(p),key['beta'],x['S'],5) for p in itertools.permutations(range(1,5)))
        out.append({'rows':rows,'key':key,'records':records})
    return out
def main():
    pf=preflight();start=time.perf_counter();cases=[]
    for kind in ('original','conjugate'):
        ip=P.parent/'progressive_joint_recovery'/('0_'+kind+'_input.json');fp=P.parent/'progressive_joint_recovery'/('0_'+kind+'_fit.json');rows=json.loads(ip.read_text())['prefixes'];key=json.loads(fp.read_text())['selected'];assert sum(map(len,rows))==688;records=scan(rows,key,83);assert records[0]['cost']==key['errors'] and len(records)<=1703
        if time.perf_counter()-start>600:raise RuntimeError('UNKNOWN_INCOMPLETE_SAFETY')
        cases.append({'kind':kind,'input_sha256':sha(ip),'frozen_fit_sha256':sha(fp),'frozen_key':key,'records':records,'selected':min(records,key=order),'improving_exchanges':sum(x['cost']<key['errors'] for x in records[1:])})
    out={'status':'COMPLETE_FIXED_BETA_Q_SUPPORT_ONE_EXCHANGE','cases':cases,'preflight':pf,'assignments':sum(len(c['records']) for c in cases),'seconds':time.perf_counter()-start,'protocol_sha256':sha(P/'PROTOCOL.md'),'producer_sha256':sha(Path(__file__)),'assignment_helper_sha256':sha(P.parent/'progressive_assignment/engine.py'),'n153_audit_sha256':sha(P.parent/'progressive_joint_recovery/audit.json'),'corpus_sha256':sha(ROOT/'data/corpus.json')};(P/'report.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'assignments':out['assignments'],'seconds':out['seconds'],'cases':[{'kind':c['kind'],'old_cost':c['frozen_key']['errors'],'best_cost':c['selected']['cost'],'remove':c['selected']['remove'],'add':c['selected']['add'],'changed_q_coordinates':c['selected']['changed_q_coordinates'],'improving_exchanges':c['improving_exchanges']} for c in cases]},indent=2))
if __name__=='__main__':main()
