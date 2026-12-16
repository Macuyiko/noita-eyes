"""Independent one-token automaton, physical oracles and Hall certificates."""
import copy,gzip,hashlib,itertools,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def single_token_table(n,K,maxt):
    # All plaintext choices, keep only paths NOT emitting this token yet.
    # This automaton uses physical position, no producer arithmetic/domain code.
    L=n-K;table=[set() for _ in range(maxt+1)]
    for initial in range(n):
        current={initial}
        for t in range(maxt+1):
            if any(p<K for p in current):table[t].add(initial)
            nxt=set()
            for position in current:
                for code in range(K):
                    if position==code:continue
                    after=code if position==L+code else position
                    nxt.add((after-1)%L if after<L else after)
            current=nxt
    return table
def algebra_bound(n,K,t):
    L=n-K;out=set()
    for slot in range(n):
        if slot<L:
            if (slot-t)%L<K:out.add(slot)
        else:
            hold=slot-L
            if any((hold-(t-release))%L<K for release in range(t)):out.add(slot)
    return out
def physical(initial,word,K):
    n=len(initial);L=n-K;pos=[initial.index(c) for c in range(n)];out=[]
    for code in word:
        token=pos.index(code);held=pos.index(L+code);out.append(token);pos[token]=L+code;pos[held]=code
        pos=[(p-1)%L if p<L else p for p in pos]
    return out
def check_screen(data,screen,n,K):
    assert screen['n']==n and screen['K']==K and screen['raw_sha256']==digest(data)
    first=[]
    for row in data:first.append({str(c):row.index(c) for c in sorted(set(row))})
    assert first==screen['first_occurrences'];maxhit=max((t for f in first for t in f.values()),default=0);automaton=single_token_table(n,K,maxhit)
    D=[set(range(n)) for _ in range(n)]
    for f in first:
        for c,t in f.items():
            theoretical=algebra_bound(n,K,t);assert automaton[t]<=theoretical
            if K>=2:assert automaton[t]==theoretical
            D[int(c)]&=theoretical
    assert [sorted(d) for d in D]==screen['domains']
    if screen['status']=='EXCLUDED_FIRST_HIT_HALL':
        cert=screen['hall'];U=cert['labels'];V=set().union(*(D[c] for c in U));assert U and len(U)==len(set(U)) and sorted(V)==cert['slots'] and len(V)<len(U) and cert['deficiency']==len(U)-len(V)
    else:
        assert screen['status']=='SURVIVES_NECESSARY_MATCHING' and screen['hall'] is None
        matching={int(k):v for k,v in screen['matching'].items()};assert sorted(matching)==list(range(n)) and len(set(matching.values()))==n and all(v in D[c] for c,v in matching.items())
    return D
def main():
    r=json.loads((P/'report.json').read_text());pf=json.loads((P/'preflight.json').read_text());assert r['producer_sha256']==sha(P/'run.py') and r['protocol_sha256']==sha(P/'PROTOCOL.md') and r['preflight_sha256']==sha(P/'preflight.json') and r['sources_sha256']==sha(P/'sources.json.gz')
    words=cells=hits=0;trace=hashlib.sha256()
    for n in (4,5):
        for K in (1,2):
            exact=single_token_table(n,K,6)
            for t in range(7):assert exact[t]<=algebra_bound(n,K,t)
            for initial in itertools.permutations(range(n)):
                initial=list(initial);q=[initial.index(c) for c in range(n)]
                for length in range(7):
                    for word in itertools.product(range(K),repeat=length):
                        raw=physical(initial,word,K);first={}
                        for t,c in enumerate(raw):first.setdefault(c,t)
                        for c,t in first.items():assert q[c] in exact[t];hits+=1
                        trace.update(json.dumps([n,K,initial,list(word),raw],separators=(',',':')).encode()+b'\n');words+=1;cells+=length
    assert words==pf['physical_words']==19296 and cells==pf['physical_cells'] and hits==pf['first_hit_checks'] and trace.hexdigest()==pf['trace_sha256']
    tinykeys=0
    for case in pf['tiny_cases']:
        data=case['data'];D=check_screen(data,case['screen'],5,2);feasible=0
        for initial in itertools.permutations(range(5)):
            tinykeys+=1;valid=True;q=[initial.index(c) for c in range(5)]
            for row in data:
                pos=q.copy()
                for token in row:
                    code=pos[token]
                    if code>=2:valid=False;break
                    held=pos.index(3+code);pos[token]=3+code;pos[held]=code;pos=[(p-1)%3 if p<3 else p for p in pos]
                if not valid:break
            if valid:assert all(q[c] in D[c] for c in range(5));feasible+=1
        assert feasible==case['feasible_full_keys'] and (not feasible or case['screen']['status']=='SURVIVES_NECESSARY_MATCHING')
    corpus=json.loads((ROOT/'data/corpus.json').read_text());actual=[corpus['full'][name] for name in corpus['names']];assert sha(ROOT/'data/corpus.json')==r['corpus_sha256'];train=[row[:2*len(row)//3] for row in actual];check_screen(train,r['actual'],83,26)
    assert sum(map(len,actual))==r['actual_full_cells_loaded']==1036 and sum(map(len,train))==r['actual_constraint_cells']==688 and r['actual_suffix_used']==r['actual_fits']==0
    with gzip.open(P/'sources.json.gz','rt',encoding='utf8') as f:sources=json.load(f)
    assert len(sources)==len(r['positives'])==32;sourcecells=0
    for i,(source,record) in enumerate(zip(sources,r['positives'])):
        rng=random.Random(140001+i);initial=list(range(83));rng.shuffle(initial);assert source['initial']==initial and source['q']==[initial.index(c) for c in range(83)] and source['key_sha256']==digest(initial) and record['source_sha256']==digest(source)
        expected=[[rng.randrange(26) for _ in row] for row in actual];assert source['words']==expected
        for word,row in zip(expected,source['panels']):assert physical(initial,word,26)==row;sourcecells+=len(row)
        data=[row[:2*len(row)//3] for row in source['panels']];D=check_screen(data,record['screen'],83,26);assert all(source['q'][c] in D[c] for c in range(83)) and record['screen']['status']=='SURVIVES_NECESSARY_MATCHING'
    for i,control in enumerate(r['controls']):
        rename=list(range(83));random.Random(140100+i).shuffle(rename);assert control['rename']==rename;data=[[rename[c] for c in row] for row in train];check_screen(data,control['screen'],83,26)
        assert control['screen']['status']==r['actual']['status']
    assert len(r['controls'])==16
    # Minimal two-coordinate physical contradiction, independently of the Hall finder.
    W3=corpus['full']['W3'];W2=corpus['full']['W2'];assert W3[0]==W2[26]==34 and 34 not in W2[:26]
    forced=set(range(26));after={(slot-26)%57 for slot in forced};assert after==set(range(31,57)) and after.isdisjoint(range(26))
    minimal={'label':34,'first_occurrences':[{'panel':'W3','position':0},{'panel':'W2','position':26}],'initial_possible_slots':list(range(26)),'W2_possible_positions_at_output26':sorted(after),'code_positions':list(range(26)),'contradiction':'No permitted output position; symbol not used earlier in W2.'}
    damaged=0
    for which in range(3):
        bad=copy.deepcopy(r['actual'])
        if which==0:bad['hall']['slots']=[0]
        elif which==1:bad['domains'][34]=[0]
        else:bad['first_occurrences'][corpus['names'].index('W2')]['34']=25
        try:check_screen(train,bad,83,26)
        except AssertionError:damaged+=1
    assert damaged==3
    out={'status':'PASS_FIRST_HIT_AUTOMATON_AND_MINIMAL_MODEL_EXCLUSION','minimal_certificate':minimal,'physical_words':words,'physical_cells':cells,'physical_first_hit_checks':hits,'tiny_initial_keys':tinykeys,'positive_known_key_cells':sourcecells,'actual_and_equivalent_screens':17,'empty_actual_domains':[c for c,d in enumerate(r['actual']['domains']) if not d],'damage_cases':damaged,'producer_sha256':sha(P/'run.py'),'checker_sha256':sha(__file__),'report_sha256':sha(P/'report.json')}
    (P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='minimal_certificate'}))
if __name__=='__main__':main()
