import hashlib,itertools,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();PN=['E1','W1','E2'];QN=['W2','E3','W3','E4','W4','E5'];Q3={'E4','W4','E5'}
r=json.loads((P/'result.json').read_text(encoding='utf-8'))
deps=[R/'data/corpus.json',P/'run.py',P/'PLAN.md',P.parent/'source_prefix_tree/result.json',P.parent/'source_word_traces/result.json']
for field,p in zip(['corpus_sha256','code_sha256','plan_sha256','prefix_result_sha256','word_result_sha256'],deps):assert r[field]==sha(p)
# Reuse prior independently audited complete universes, binding CURRENT files.
for folder in ['source_prefix_tree','source_word_traces']:
    base=P.parent/folder;ap=base/'audit.json';a=json.loads(ap.read_text());assert a['status']=='PASS'
    assert sha(base/'check.py')==a['checker_sha256'] and sha(base/'result.json')==a['result_sha256']
    for rel,h in a['dependencies'].items():assert sha(R/rel)==h
    deps.extend([ap,base/'check.py'])
prefix=json.loads(deps[3].read_text(encoding='utf-8'));word=json.loads(deps[4].read_text(encoding='utf-8'))
c=json.loads(deps[0].read_text())['full'];assert sum(map(len,c.values()))==1036
def independent_rules(a,b,same):
    result=[]
    for i in range(1,len(a)):
        for j in range(1,len(b)):
            if same and i>=j:continue
            last_a={};last_b={}
            for k in range(min(len(a)-i+1,len(b)-j+1)):
                x,y=a[i-1+k],b[j-1+k]
                if last_a.get(x,-1)!=last_b.get(y,-1):result.append([i,j,k]);break
                last_a[x]=k;last_b[y]=k
    return sorted(result,key=lambda x:(x[2],x[0],x[1]))
def inspect(text,raw,ps,qs,saved):
    assert not saved['limited'];names=list(raw);rules={}
    def conflict(a,pa,b,pb):
        if names.index(a)>names.index(b):a,pa,b,pb=b,pb,a,pa
        key=a+'/'+b
        if key not in rules:rules[key]=independent_rules(raw[a],raw[b],a==b)
        for i,j,k in rules[key]:
            if all(text[pa+i+t]==text[pb+j+t] for t in range(k)):return [i,j,k]
        return None
    def positions(p):return [m.start() for m in re.finditer('(?='+re.escape(p)+')',text)]
    expected_cases=[(p,q) for p in ps for q in qs if p['prefix'][:2]==q[:2] and p['prefix'][2]!=q[2]]
    assert len(expected_cases)==len(saved['cases']);all_survivors=[]
    for (p,q),case in zip(expected_cases,saved['cases']):
        assert case['p']==p and case['qprefix']==q;domains={};kept={}
        for n in QN:
            depth=20 if n in Q3 else 9 if n=='E3' else 5
            values=[s for s in positions(q[:depth]) if s+len(raw[n])<=len(text)]
            if n=='E3':values=[s for s in values if text[s+9]!=q[9]]
            if n in ['W2','W3']:values=[s for s in values if text[s+5]!=q[5]]
            domains[n]=values
            kept[n]=[s for s in values if conflict(n,s,n,s) is None and all(conflict(other,p['starts'][other],n,s) is None for other in PN)]
        assert domains==case['domains'] and kept==case['kept']
        survivors=[]
        for values in itertools.product(*(kept[n] for n in QN)):
            assignment=dict(zip(QN,values))
            if len({text[assignment[n]+20] for n in Q3})!=3:continue
            if text[assignment['W2']+5]==text[assignment['W3']+5]:continue
            if all(conflict(a,assignment[a],b,assignment[b]) is None for a,b in itertools.combinations(QN,2)):
                survivors.append(dict(p=p,qprefix=q,starts=dict(p['starts'],**assignment)))
        assert len(survivors)==case['survivors'];all_survivors.extend(survivors)
    canonical=lambda entries:{json.dumps(x,sort_keys=True) for x in entries}
    assert canonical(all_survivors)==canonical(saved['survivors']) and len(all_survivors)==len(saved['survivors'])
    for key,value in saved['checks'].items():
        a,b=key.split('/');na,pa=a.split(':');nb,pb=b.split(':');assert conflict(na,int(pa),nb,int(pb))==value
    for key,manifest in saved['rules_manifest'].items():
        a,b=key.split('/')
        if key not in rules:rules[key]=independent_rules(raw[a],raw[b],a==b)
        assert manifest==dict(count=len(rules[key]),sha256=hashlib.sha256(json.dumps(rules[key],separators=(',',':')).encode()).hexdigest())
    assert len(saved['checks'])<=1_000_000 and saved['nodes']<=1_000_000
    if all(any(not case['kept'][n] for n in QN) for case in saved['cases']):assert saved['nodes']==0
    return dict(cases=len(expected_cases),survivors=len(all_survivors),empty_E3_domains=sum(not case['kept']['E3'] for case in saved['cases']))
keys=word['calibration'];rows=prefix['calibration']['rows'];cal=r['calibration'];truth={};offset=0;calraw={}
for n,plain in rows.items():
    truth[n]=offset;offset+=len(plain)+2
    # Explicit destinations and card tracking independently replay the key.
    cards=keys['initial'][:];outputs=[]
    for ch in plain:
        destination=[None]*83
        for newpos,oldpos in enumerate(keys['permutations'][ch]):destination[newpos]=cards[oldpos]
        cards=destination;outputs.append(cards[0])
    calraw[n]=outputs
assert truth==cal['truth'] and calraw==cal['raw']
assert cal['p']==dict(prefix=rows['E1'][:24],starts={n:truth[n] for n in PN})
assert cal['qprefixes']==[x['prefix'] for x in prefix['calibration']['positive']['q_complete']]
calibration=inspect(prefix['calibration']['source'],calraw,[cal['p']],cal['qprefixes'],cal['result'])
assert any(x['starts']==truth for x in cal['result']['survivors'])
summary={};raw={n:a[1:] for n,a in c.items()}
for mode,case in r['sources'].items():
    path=R/r['normalized'][mode]['path'];assert sha(path)==r['normalized'][mode]['sha256'];deps.append(path)
    summary[mode]=inspect(path.read_text(encoding='utf-8'),raw,word['sources'][mode]['survivors'],[x['prefix'] for x in prefix['sources'][mode]['q_complete']],case)
receipt=dict(status='PASS',checker_sha256=sha(Path(__file__)),result_sha256=sha(P/'result.json'),dependencies={str(p.relative_to(R)):sha(p) for p in deps},summary=summary,calibration=calibration)
(P/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
