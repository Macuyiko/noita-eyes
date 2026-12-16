"""Independent card deletion/reinsertion evaluator; no heuristic refitting."""
import collections,hashlib,importlib.util,itertools,json,math,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
T=list(itertools.combinations(range(9),3));M=[sum(1<<x for x in t)for t in T]
WINDOWS=[('H1','E2',40,71,'E2',75),('H3','E4',69,102,'W4',72),('H5','W1',30,57,'E2',35),('S','E1',34,50,'W1',34)]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def module(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def evaluate(rows,external,key):
    frequencies=collections.Counter();heads={};states=[];flat=[]
    for panel,row in rows.items():
        deck=list(range(9))
        for i,c in enumerate(row):
            states.append(deck.copy());cards={a for a in range(9)if key[c]>>a&1};indices=[deck.index(a)for a in cards];indices.sort()
            head=sum(1<<i for i in indices);heads[panel,i]=head;flat.append(head);frequencies[head]+=1
            selected=[deck[i]for i in indices]
            for index in reversed(indices):del deck[index]
            deck[:0]=selected
    tiecells=[]
    for name,a,start,end,b,target in WINDOWS:
        for delta in range(end-start):
            x=(a,start+delta-external);y=(b,target+delta-external)
            if x in heads and y in heads:tiecells.append((x,y))
    top=sorted([h for h in frequencies if h!=7],key=lambda h:(-frequencies[h],T[M.index(h)]))[:41]
    count=len(flat);tail=count-sum(frequencies[h]for h in top);hamming=sum((heads[a]^heads[b]).bit_count()for a,b in tiecells)
    entropy=count*math.log(count)-sum(f*math.log(f)for f in frequencies.values());illegal=frequencies[7]
    return dict(energy=8*hamming+2*tail+entropy+64*illegal,tail=tail,hamming=hamming,support=len([h for h in frequencies if h!=7]),illegal=illegal,heads_sha256=digest(flat),states_sha256=digest(states))
def main():
    begin=time.monotonic();result=json.loads((HERE/'result.json').read_text());sources=json.loads((HERE/'sources.json').read_text());full=json.loads((ROOT/'data/corpus.json').read_text())['full']
    priorpath=ROOT/'experiments/direct_triple_word_ties/check.py';prior=module('source_audit',priorpath)
    for i,src in enumerate(sources):assert src['seed']==823000+i;prior.check_source(src,full)
    validations=json.loads((HERE/'validation.json').read_text());assert len(validations)==256;rng=random.Random(823999)
    rows=[{n:r[:s['cuts'][n]]for n,r in s['rows'].items()}for s in sources]
    for case,record in enumerate(validations):
        index=case%2;assert record['case']==case and record['source']==index
        key=[sum(1<<a for a in t)for t in sources[index]['key']]if case<2 else rng.sample(M,84)
        assert record['key']==key and record['key_sha256']==digest(key);expected=evaluate(rows[index],int(sources[index]['external']),key)
        for k,v in expected.items():
            if k=='energy':assert abs(v-record[k])<1e-8
            else:assert v==record[k]
    assert len(result['sources'])==1 and not result['gate']and result['actual']=={}
    fit=result['sources'][0]['fit'];assert fit==json.loads((HERE/'source0.json').read_text());assert fit['cells']==817 and fit['ties']==86 and fit['workers']==8 and fit['max_proposals']==200000 and fit['deadline_seconds']==60
    assert fit['training_sha256']==digest(rows[0]);expected_ties=[]
    for label,a,start,end,b,target in WINDOWS:
        for delta in range(end-start):
            i=start+delta-1;j=target+delta-1
            if 0<=i<len(rows[0][a])and 0<=j<len(rows[0][b]):expected_ties.append((a,i,b,j,label))
    assert fit['ties_sha256']==digest(expected_ties)
    endpoint=[]
    for i,rec in enumerate(fit['restarts']):
        assert rec['restart']==i and rec['seed']==823100+i;assert sorted(rec['key_masks'])==sorted(M)
        assert rec['proposals']==200000 and not rec['timed_out']and not rec['valid']and rec['first_valid']==0
        assert 0<=rec['accepted']<=rec['proposals'];expected=evaluate(rows[0],1,rec['key_masks'])
        for k in ['tail','hamming','support','illegal']:assert rec[k]==expected[k]
        assert abs(rec['energy']-expected['energy'])<1e-8
        assert expected['hamming']or expected['illegal']or expected['support']>41
        assert rec['energy']<=rec['initial_energy'];endpoint.append({k:rec[k]for k in ['restart','energy','hamming','tail','support','illegal','proposals']})
    assert fit['selected_restart']is None and 'call'not in fit;assert result['sources'][0]['recovery']==dict(passed=False,reason='no valid training key')
    for p,h in result['hashes'].items():assert sha(ROOT/p)==h
    audit=dict(status='PASS',source_full_cells=sum(sum(map(len,s['rows'].values()))for s in sources),validation_charts=256,endpoint_charts=8,proposal_replay='not independently reproduced; score and source/evaluation independently checked',endpoints=endpoint,source_known_objectives=[validations[i]['energy']for i in range(2)],seconds=time.monotonic()-begin,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in [HERE/'PLAN.md',HERE/'run.py',HERE/'search.c',HERE/'search.dll',HERE/'sources.json',HERE/'validation.json',HERE/'source0.json',HERE/'result.json',HERE/'check.py',priorpath,ROOT/'experiments/direct_triple_unknown/check.py']})
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit))
if __name__=='__main__':main()
