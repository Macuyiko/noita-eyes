"""Independent position-table source, oracle, full bounded-search replay audit."""
import copy,hashlib,itertools,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(v):return hashlib.sha256(json.dumps(v,separators=(',',':'),sort_keys=True).encode()).hexdigest()
def advance(positions,token,K):
    n=len(positions);L=n-K;where=positions[token];assert where<K
    held=positions.index(L+where);p=positions.copy();p[token]=L+where;p[held]=where
    return [(v-1)%L if v<L else v for v in p],where
def decode(q,row,K):
    assert sorted(q)==list(range(len(q)));pos=list(range(len(q)));word=[]
    for c in row:pos,code=advance(pos,q[c],K);word.append(code)
    return word,pos
def replay(data,n,K,node_cap,cell_cap):
    # Re-execute the frozen branch schedule using token->position, opposite to
    # producer's position->token arrays. No producer import or source truth.
    count={'nodes':0,'cells':0,'rejected':0};best={'consumed':0,'q':[None]*n,'offsets':[0]*len(data),'token_state_sha256':digest([list(range(n)) for _ in data])};answer=None
    class Stop(Exception):pass
    def visit(q,positions,offsets):
        nonlocal best,answer
        if count['nodes']==node_cap:raise Stop('NODE_CAP')
        count['nodes']+=1
        while True:
            before=offsets.copy()
            for j,row in enumerate(data):
                while offsets[j]<len(row) and q[row[offsets[j]]] is not None:
                    token=q[row[offsets[j]]]
                    if positions[j][token]>=K:count['rejected']+=1;return False
                    if count['cells']==cell_cap:raise Stop('CELL_CAP')
                    count['cells']+=1;positions[j],_=advance(positions[j],token,K);offsets[j]+=1
                    if sum(offsets)>best['consumed']:
                        states=[[p.index(v) for v in range(n)] for p in positions]
                        best={'consumed':sum(offsets),'q':q.copy(),'offsets':offsets.copy(),'token_state_sha256':digest(states)}
            if offsets==before:break
        if all(offsets[j]==len(row) for j,row in enumerate(data)):
            answer=q.copy();unused=iter(sorted(set(range(n))-{v for v in q if v is not None}))
            for c in range(n):
                if answer[c] is None:answer[c]=next(unused)
            return True
        domains={};occurrences={};used={v for v in q if v is not None}
        for j,row in enumerate(data):
            if offsets[j]==len(row):continue
            c=row[offsets[j]];assert q[c] is None;allowed={token for token,v in enumerate(positions[j]) if v<K}-used
            domains[c]=allowed if c not in domains else domains[c]&allowed;occurrences[c]=occurrences.get(c,0)+1
        if any(not values for values in domains.values()):count['rejected']+=1;return False
        choice=sorted(domains,key=lambda c:(len(domains[c]),-occurrences[c],c))[0]
        for token in sorted(domains[choice]):
            child=q.copy();child[choice]=token
            if visit(child,[row.copy() for row in positions],offsets.copy()):return True
        return False
    reason=None
    try:visit([None]*n,[list(range(n)) for _ in data],[0]*len(data))
    except Stop as e:reason=str(e)
    return {'status':'SAT' if answer is not None else ('UNKNOWN' if reason else 'INFEASIBLE'),'reason':reason,'q':answer,'counts':count,'best_prefix':best}
def verify_checkpoint(data,K,state):
    n=len(state['q']);values=[v for v in state['q'] if v is not None];assert len(set(values))==len(values) and all(0<=v<n for v in values)
    physical=[]
    for j,row in enumerate(data):
        pos=list(range(n));offset=state['offsets'][j];assert 0<=offset<=len(row)
        for c in row[:offset]:assert state['q'][c] is not None;pos,_=advance(pos,state['q'][c],K)
        physical.append([pos.index(v) for v in range(n)])
    assert state['consumed']==sum(state['offsets']) and state['token_state_sha256']==digest(physical)
def main():
    report=json.loads((P/'report.json').read_text());bindings=report['bindings'];assert bindings==json.loads((P/'bindings.json').read_text()) and bindings['producer_sha256']==sha(P/'run.py') and bindings['protocol_sha256']==sha(P/'PROTOCOL.md') and bindings['preflight_sha256']==sha(P/'preflight.json') and bindings['corpus_sha256']==sha(ROOT/'data/corpus.json')
    corpus=json.loads((ROOT/'data/corpus.json').read_text());lengths=[len(corpus['full'][n]) for n in corpus['names']];cells=0
    for i in range(4):
        d=json.loads((P/f'plant{i}.json').read_text());rng=random.Random(139001+i);initial=list(range(83));rng.shuffle(initial);assert initial==d['initial'] and d['q']==[initial.index(c) for c in range(83)]
        words=[[rng.randrange(26) for _ in range(n)] for n in lengths];assert d['words']==words
        for raw,word in zip(d['panels'],words):assert decode(d['q'],raw,26)[0]==word and all(a!=b for a,b in zip(raw,raw[1:]));cells+=len(raw)
        e=json.loads((P/f'conjugate{i}.json').read_text());rename=list(range(83));random.Random(139100+i).shuffle(rename);assert e['initial']==[rename[c] for c in initial] and e['q']==[e['initial'].index(c) for c in range(83)] and e['panels']==[[rename[c] for c in row] for row in d['panels']] and e['words']==words
        for raw,word in zip(e['panels'],words):assert decode(e['q'],raw,26)[0]==word;cells+=len(raw)
    pre=json.loads((P/'preflight.json').read_text());assert len(pre['cases'])==32 and pre['zero_node_cell_wall']=='UNKNOWN' and pre['negative_fixtures']==3;oraclekeys=0
    for case in pre['cases']:
        keys=[]
        for q in itertools.permutations(range(5)):
            oraclekeys+=1
            try:
                for row in case['data']:decode(q,row,2)
            except AssertionError:continue
            keys.append(list(q))
        r=case['result'];assert len(keys)==case['oracle_count'] and r['status']==('SAT' if keys else 'INFEASIBLE') and (not keys or r['q'] in keys)
        verify_checkpoint(case['data'],2,r['best_prefix']);re=replay(case['data'],5,2,100000,2000000)
        for field in re:assert re[field]==r[field],field
    completed=0;summary=[]
    for r in report['results']:
        path=P/(r['label']+'.json');assert r['input_sha256']==sha(path) and r['producer_sha256']==sha(P/'run.py') and r['exit_code']==0;d=json.loads(path.read_text());train=[row[:2*len(row)//3] for row in d['panels']]
        assert r['limits']=={'nodes':100000,'cells':2000000,'wall_seconds':120} and r['counts']['nodes']<=100000 and r['counts']['cells']<=2000000
        verify_checkpoint(train,26,r['best_prefix']);re=replay(train,83,26,100000,2000000)
        for field in re:assert re[field]==r[field],field
        completed+=r['counts']['nodes'];q=r['q'];assert r['prefix_label_coverage']==len({v for row in train for v in row})
        if q is None:assert r['status']=='UNKNOWN' and r['reason'] in ('NODE_CAP','CELL_CAP','WALL_CAP') and r['suffix_correct'] is None and not r['recovery_pass']
        else:
            valid=True;good=0
            for row,word in zip(d['panels'],d['words']):
                try:codes,_=decode(q,row,26)
                except AssertionError:valid=False;continue
                good+=sum(a==b for a,b in zip(codes[2*len(row)//3:],word[2*len(row)//3:]))
            assert good==r['suffix_correct'] and valid==r['full_valid'] and r['recovery_pass']==(q==d['q'] and valid and good==348)
        summary.append({'label':r['label'],'status':r['status'],'reason':r['reason'],'counts':r['counts'],'maximum_consumed':r['best_prefix']['consumed'],'prefix_label_coverage':r['prefix_label_coverage']})
    assert not report['results'][-1]['recovery_pass'] or len(report['results'])==8
    d=json.loads((P/'plant0.json').read_text());train=[row[:2*len(row)//3] for row in d['panels']];state=report['results'][0]['best_prefix'];damaged=0
    for which in range(3):
        bad=copy.deepcopy(state)
        if which==0:bad['consumed']+=1
        elif which==1:bad['token_state_sha256']='0'*64
        else:
            assigned=[i for i,v in enumerate(bad['q']) if v is not None];bad['q'][assigned[1]]=bad['q'][assigned[0]]
        try:verify_checkpoint(train,26,bad)
        except AssertionError:damaged+=1
    assert damaged==3
    out={'status':'PASS_INDEPENDENT_ARRAY_SOURCE_ORACLES_AND_COMPLETE_BOUNDED_REPLAY','summary':summary,'source_cells':cells,'tiny_initial_keys_checked':oraclekeys,'full_search_nodes_replayed':completed,'damage_cases':damaged,'producer_sha256':sha(P/'run.py'),'checker_sha256':sha(__file__),'report_sha256':sha(P/'report.json')}
    (P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
