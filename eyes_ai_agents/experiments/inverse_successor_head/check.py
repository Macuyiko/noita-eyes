from pathlib import Path
import collections,hashlib,itertools,json

P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((P/'result.json').read_text(encoding='utf-8'))
for name,digest in r['hashes'].items():assert sha(R/name)==digest
full=json.loads((R/'data/corpus.json').read_text())['full'];assert sum(map(len,full.values()))==1036
prior=json.loads((R/'experiments/book_arbitrary_iv/result.json').read_text(encoding='utf-8'))
ci=json.loads((R/'experiments/omission_actual/inputs.json').read_text())
control=dict(zip(full,next(x['full'] for x in ci['cases'] if x['name']=='control')))

def inspect(plain,fullrows,saved):
    events=[];positive={};negative={}
    for name,text in plain.items():
        assert len(text)==len(fullrows[name])-1
        for i in range(1,len(text)-1):
            triple=fullrows[name][i:i+3];assert len(triple)==3
            pair=text[i:i+2];returned=triple[0]==triple[2]
            event=dict(panel=name,source_input_start=i,full_raw_trace=[i,i+3],pair=pair,returned=returned)
            events.append(event)
            (positive if returned else negative).setdefault(pair,[]).append(event)
    assert events==saved['events'] and positive==saved['positive'] and negative==saved['negative']
    grouped=collections.defaultdict(dict)
    for pair,records in positive.items():grouped[pair[0]][pair[1]]=records[0]
    bad={a:b for a,b in grouped.items() if len(b)>1}
    reported={x['first']:{b:record for b,record in x['returns']} for x in saved['head_conflicts']}
    assert bad==reported
    wordbad=sorted(set(positive)&set(negative));assert wordbad==sorted(saved['word_conflicts'])
    assert saved['status']==('REJECT_FIXED_ASSIGNMENT' if bad or wordbad else 'NO_OBSTRUCTION')

def physical(gs,D):
    n=len(D);heads=[g[0] for g in gs];assert len(set(heads))==len(heads)
    inverses=[[g.index(i) for i in range(n)] for g in gs]
    initial_positions=[D.index(card) for card in range(n)];entry=D[0];count=0
    relation={}
    for a,ia in enumerate(inverses):
        positions_a=[ia[x] for x in initial_positions];returned=[]
        for b,ib in enumerate(inverses):
            positions_b=[ib[x] for x in positions_a];got=positions_b.index(0)==entry
            assert got==(heads[b]==ia[0]);count+=1
            if got:returned.append(b)
        assert len(returned)<=1;relation[a]=returned
    return count,relation

count=0
ps=list(itertools.permutations(range(3)))
for gs in itertools.product(ps,repeat=3):
    if len({p[0] for p in gs})!=3:continue
    for D in ps:count+=physical(gs,D)[0]
assert count==r['tiny_pair_initial_cases']==2592
_,allowed=physical(r['allowed_key'],list(range(4)))
assert {str(k):v for k,v in allowed.items()}==r['allowed_returns']=={'0':[2],'1':[2],'2':[2]}
large=0
for fixture in r['large_fixtures']:large+=physical(fixture['updates'],fixture['initial'])[0]
assert large==8*37*37
inspect({'N':'xabxac'},{'N':[82,0,1,0,2,3,2]},r['negative'])
# Old same-word invariant passes: all shared source substrings have isomorphic traces.
plain='xabxac';cipher=[0,1,0,2,3,2]
def pattern(seq):
    seen={};return [seen.setdefault(x,len(seen)) for x in seq]
for i in range(1,6):
    for j in range(i+1,6):
        k=0
        while i+k<6 and j+k<6 and plain[i+k]==plain[j+k]:k+=1
        assert pattern(cipher[i-1:i+k])==pattern(cipher[j-1:j+k])
cal=prior['calibration'];calplain={n:cal['pool']['plant_'+n] for n in cal['raw']}
inspect(calplain,{n:[82]+row for n,row in cal['raw'].items()},r['calibration'])
known=json.loads((R/'experiments/source_word_traces/result.json').read_text())['calibration']['permutations']
assert len({p[0] for p in known.values()})==len(known)
for event in r['calibration']['events']:
    a,b=event['pair'];assert event['returned']==(known[a].index(0)==known[b][0])
summary=[]
for case,old in zip(r['cases'],prior['cases']):
    assert (case['profile'],case['name'])==(old['profile'],old['name'])
    rows=full if case['name']=='actual' else control;plain=old['result']['passages']
    inspect(plain,rows,case['result'])
    for q in case['renames']:
        assert sorted(q)==list(range(83));inspect(plain,{n:[q[x] for x in row] for n,row in rows.items()},case['result'])
    summary.append(dict(profile=case['profile'],case=case['name'],status=case['result']['status']))
    print(summary[-1])
keys=json.dumps([r['allowed_key'],r['large_fixtures']],sort_keys=True,separators=(',',':')).encode()
receipt=dict(status='PASS',summary=summary,tiny_physical_cases=count,large_physical_cases=large,
             known_fixture_keys_sha256=hashlib.sha256(keys).hexdigest(),result_sha256=sha(P/'result.json'),
             checker_sha256=sha(Path(__file__)),import_initial_sha256=sha(P/'run.import_initial.py'))
(P/'check.json').write_text(json.dumps(receipt,indent=2)+'\n')
