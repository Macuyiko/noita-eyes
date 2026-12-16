from pathlib import Path
import collections,hashlib,itertools,json,random,sys

P=Path(__file__).resolve().parent;R=P.parent.parent
sys.path.insert(0,str(R))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def scan(plain,raw):
    positive={};negative={};events=[]
    for n,text in plain.items():
        assert len(text)==len(raw[n])
        for i in range(1,len(text)-1):
            pair=text[i:i+2];returned=raw[n][i-1]==raw[n][i+1]
            event=dict(panel=n,source_input_start=i,full_raw_trace=[i,i+3],pair=pair,returned=returned)
            events.append(event);table=positive if returned else negative
            table.setdefault(pair,[]).append(event)
    conflicts=[];byfirst=collections.defaultdict(list)
    for pair,where in positive.items():byfirst[pair[0]].append((pair[1],where[0]))
    for first,values in byfirst.items():
        if len(values)>1:conflicts.append(dict(first=first,returns=values))
    word_conflicts=[pair for pair in positive if pair in negative]
    return dict(positive=positive,negative=negative,events=events,head_conflicts=conflicts,word_conflicts=word_conflicts,
                status='REJECT_FIXED_ASSIGNMENT' if conflicts or word_conflicts else 'NO_OBSTRUCTION')

def main():
    perms=list(itertools.permutations(range(3)));tiny=0
    for gs in itertools.product(perms,repeat=3):
        if len({g[0] for g in gs})<3:continue
        for D in perms:
            successors={}
            for a,g in enumerate(gs):
                returning=[]
                for b,q in enumerate(gs):
                    entry=D[0];after_a=[D[x] for x in g];after_b=[after_a[x] for x in q]
                    returned=entry==after_b[0]
                    assert returned==(q[0]==g.index(0));tiny+=1
                    if returned:returning.append(b)
                assert len(returning)<=1;successors[a]=returning
    assert tiny==2592
    allowed=[[1,2,3,0],[2,1,3,0],[3,1,2,0]]
    assert len({g[0] for g in allowed})==3
    returning={a:[b for b,q in enumerate(allowed) if g[q[0]]==0] for a,g in enumerate(allowed)}
    assert returning=={0:[2],1:[2],2:[2]}
    from experiments.source_nine_traces.run import raw_rules
    negative=scan({'N':'xabxac'},{'N':[0,1,0,2,3,2]})
    assert negative['head_conflicts'] and not negative['word_conflicts']
    rules=raw_rules({'N':[0,1,0,2,3,2]},'N','N')
    assert not any('xabxac'[i:i+k]=='xabxac'[j:j+k] for i,j,k in rules)
    rng=random.Random(319001);large=[]
    for index in range(8):
        heads=rng.sample(range(1,83),37);gs=[]
        for head in heads:
            tail=[v for v in range(83) if v!=head];rng.shuffle(tail);gs.append([head]+tail)
        D=list(range(83));rng.shuffle(D)
        for a,g in enumerate(gs):
            for b,q in enumerate(gs):
                assert (D[0]==D[g[q[0]]])==(q[0]==g.index(0))
        large.append(dict(updates=gs,initial=D))
    corpus=json.loads((R/'data/corpus.json').read_text())['full'];assert sum(map(len,corpus.values()))==1036
    priorp=R/'experiments/book_arbitrary_iv/result.json';prior=json.loads(priorp.read_text(encoding='utf-8'));assert prior['terminal']
    cal=prior['calibration'];calplain={n:cal['pool']['plant_'+n] for n in cal['raw']};cal_result=scan(calplain,cal['raw']);assert cal_result['status']=='NO_OBSTRUCTION'
    known=json.loads((R/'experiments/source_word_traces/result.json').read_text())['calibration']['permutations']
    for event in cal_result['events']:
        a,b=event['pair'];assert event['returned']==(known[a][known[b][0]]==0)
    ci=json.loads((R/'experiments/omission_actual/inputs.json').read_text());control=dict(zip(corpus,next(c['full'] for c in ci['cases'] if c['name']=='control')))
    cases=[]
    for case in prior['cases']:
        raw={n:row[1:] for n,row in (corpus if case['name']=='actual' else control).items()}
        plain=case['result']['passages'];got=scan(plain,raw);transports=[]
        for i in range(16):
            rng=random.Random(319100+i);q=list(range(83));rng.shuffle(q)
            changed={n:[q[v] for v in row] for n,row in raw.items()}
            result=scan(plain,changed);assert result==got;transports.append(q)
        cases.append(dict(profile=case['profile'],name=case['name'],result=got,renames=transports))
        print(case['profile'],case['name'],got['status'],'positive pairs',list(got['positive']),'conflicts',got['head_conflicts'],flush=True)
    paths=[R/'data/corpus.json',priorp,R/'experiments/source_word_traces/result.json',R/'experiments/source_nine_traces/run.py',R/'experiments/omission_actual/inputs.json',Path(__file__),P/'PLAN.md']
    result=dict(hashes={str(p.relative_to(R)):sha(p) for p in paths},tiny_pair_initial_cases=tiny,allowed_key=allowed,allowed_returns=returning,
                negative=negative,large_fixtures=large,calibration=cal_result,cases=cases)
    (P/'result.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
if __name__=='__main__':main()
