import hashlib,json,sys
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parent.parent;sys.path.insert(0,str(ROOT))
from experiments.omission_graph_inference.validators import graph,trace_audit
from experiments.polyphonic_pair_blocks.audit_helpers import source_counts,validate
from experiments.polyphonic_viterbi.reference import decode as reference
from experiments.numeric_middle_deck.run import model
from experiments.omission_pair_graph.run import realize
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
r=json.loads((P/'result.json').read_bytes());assert r['terminal']
assert r['corpus_sha256']==sha((ROOT/'data/corpus.json').read_bytes())
lengths=list(map(len,json.loads((ROOT/'data/corpus.json').read_bytes())['full'].values()));assert sum(lengths)==1036
for name,h in r['dependencies'].items():assert sha((ROOT/name).read_bytes())==h,name
priorraw=(ROOT/'experiments/polyphonic_pair_blocks/result.json').read_bytes();assert sha(priorraw)==r['prior_sha256'];prior=json.loads(priorraw)

def direct(rows,C,F):
    q={c:i for i,c in enumerate(C)}
    return [[F[q[c]-int(t>0 and q[row[t-1]]<q[c])] for t,c in enumerate(row)] for row in rows]

def context_audit(rows,texts,key,limit=1000000):
    """Independent complete direct-assignment traversal; no precomputed DAG."""
    n=len(key)//2;occurrences=[[] for _ in range(n)]
    for row,text in zip(rows,texts):
        for t,(c,ch) in enumerate(zip(row,text)):occurrences[c].append((row[t-1] if t else None,ch))
    states=[];answer=None;capped=False
    def visit(C,F):
        nonlocal answer,capped
        if len(states)>=limit:capped=True;return False
        used=set(C);state=dict(C=list(C),F=list(F),extensions=[]);states.append(state)
        if len(C)==n:answer=dict(C=C,F=F);return True
        for c in range(n):
            if c in used:continue
            pair=key[2*c:2*c+2]
            for upper in sorted(set(pair)):
                lower=pair[1] if upper==pair[0] else pair[0]
                if F and lower!=F[-1]:continue
                if any(ch!=(lower if prev is not None and prev in used else upper) for prev,ch in occurrences[c]):continue
                state['extensions'].append([c,upper])
                if visit(C+[c],F+[upper]):return True
                if capped:return False
        return False
    visit([],[])
    return dict(status='SAT' if answer is not None else ('UNKNOWN_LIMIT' if capped else 'UNSAT_LEARNED_MAP_AND_TEXT'),states=states,witness=answer)

# Separate context feasibility oracle over alltinyorders/orientations.
import itertools
for case in r['tiny']:
    n=case['n'];kind=case['kind'];C=list(reversed(range(n)));F=[i%(kind+1) for i in range(n)];q={c:i for i,c in enumerate(C)}
    rows=[list(range(n))+[1,0],list(reversed(range(n)))+[1,0]];plain=direct(rows,C,F)
    key=[v for c in range(n) for v in (F[q[c]],F[q[c]-1])]
    good=context_audit(rows,plain,key);assert good['status']=='SAT' and direct(rows,good['witness']['C'],good['witness']['F'])==plain
    bad=[list(a) for a in plain];bad[0][2]=99;assert context_audit(rows,bad,key)['status']=='UNSAT_LEARNED_MAP_AND_TEXT'
    assert case['positive']=='SAT' and case['negative']=='UNSAT_LEARNED_MAP_AND_TEXT'

summary=[];restart_keys=0;nominal=[];proofs=[];stats=np.zeros(6,dtype=np.int64);sourcegrams={}
for li,lang in enumerate(('en','fi')):
    m=model(lang);assert all(m[k]==r['sources'][lang][k]==prior['sources'][lang][k] for k in r['sources'][lang])
    values,probs,scoregram,cache=source_counts(lang,m,sha)
    if lang=='en':
        tr=[row[:2*len(row)//3] for row in r['plants']['en'][0]['rows']]
        assert trace_audit(P/'trace.npz',tr,m,'en')==r['trace_audit']
    for i,(p,f) in enumerate(zip(r['plants'][lang],r['fits'][lang])):
        assert p['seed']==302001+1000*li+i and p['plaintext']==prior['plants'][lang][i]['plaintext']
        assert p['key_sha256'] not in {a['key_sha256'] for pp in prior['plants'].values() for a in pp}
        assert list(map(len,p['rows']))==lengths and sorted(p['C'])==list(range(83)) and direct(p['rows'],p['C'],p['F'])==p['plaintext']
        for name,obj in [('input_sha256',p['rows']),('key_sha256',[p['C'],p['F']]),('plaintext_sha256',p['plaintext']),('reading_sha256',p['pairs'])]:assert p[name]==sha(dump(obj))
        q={c:j for j,c in enumerate(p['C'])};assert p['pairs']==[v for c in range(83) for v in (p['F'][q[c]],p['F'][q[c]-1])]
        training=[row[:2*len(row)//3] for row in p['rows']];assert sum(map(len,training))==688
        assert f['status']=='HEURISTIC_CANDIDATE' and len(f['restarts'])==4
        for j,rec in enumerate(f['restarts']):
            assert rec['seed']==303900+10000*li+100*i+j and rec['proposals']==100000
            for name,key in [('key',rec['key']),('initial',rec['initial'])]:
                assert len(key)==166 and all(0<=v<m['size'] for v in key) and graph(key)==dict(odd=[],connected=True)
                assert rec['key_sha256' if name=='key' else 'initial_sha256']==sha(dump(key))
            _,score=validate(training,rec['key'],m,probs,scoregram);assert abs(score-rec['score'])<1e-6
            st=rec['stats'];assert st[0]+st[1]==100000 and sum(st[2:5])==100000 and 0<=st[5]<=st[4];stats+=st
            w=realize([rec['key'][t:t+2] for t in range(0,166,2)]);assert w is not None
            qq={c:t for t,c in enumerate(w['C'])}
            for c in range(83):
                t=qq[c];assert sorted(rec['key'][2*c:2*c+2])==sorted([w['F'][t],w['F'][t-1] if t else w['first_lower']])
            nominal.append(dict(lang=lang,case=i,restart=j,input_map_sha256=rec['key_sha256'],witness=w));restart_keys+=1
        selected=max(range(4),key=lambda j:f['restarts'][j]['score']);assert selected==f['selected'] and f['key']==f['restarts'][selected]['key'] and f['key_sha256']==f['restarts'][selected]['key_sha256']
        predicted,_=validate(training,f['key'],m,probs,scoregram,f['training_prediction'])
        validate(p['rows'],f['key'],m,probs,scoregram,f['relaxed_decoded'])
        proof=context_audit(training,f['training_prediction'],f['key']);assert proof['status']==f['reconstruction']['status']=='UNSAT_LEARNED_MAP_AND_TEXT'
        assert f['reconstruction']['nodes']<=1000000 and not f['reconstruction']['witness'] and 'physical_decoded' not in f
        proofs.append(dict(lang=lang,case=i,scope='ONLY selectednominalmap plus its predictedtrainingtext',proof=proof))
        correct=sum(sum(a==b for a,b in zip(row[2*len(row)//3:],truth[2*len(truth)//3:])) for row,truth in zip(f['relaxed_decoded'],p['plaintext']))
        assert correct==f['relaxed_suffix_correct']
        summary.append(dict(lang=lang,index=i,relaxed_correct=correct,reconstruction=f['reconstruction']['status'],producer_nodes=f['reconstruction']['nodes'],independent_states=len(proof['states']),seconds=f['seconds']))
    assert r['actual_fits'][lang]==dict(admitted=False);sourcegrams[lang]=len(cache)
assert restart_keys==16 and stats[0]+stats[1]==1600000
out=dict(result_sha256=sha((P/'result.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()),nominal_builder_sha256=sha((ROOT/'experiments/omission_pair_graph/run.py').read_bytes()),restart_keys_audited=restart_keys,total_stats=stats.tolist(),source_grams=sourcegrams,nominal_witnesses=nominal,context_proofs=proofs,cases=summary,scope='Allsavedkeysscores; every256traceproposal; fourcompletecontextUNSATtrees; notall1.6mproposals')
(P/'check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ('nominal_witnesses','context_proofs')}))
