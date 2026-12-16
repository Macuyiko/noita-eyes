from pathlib import Path
import hashlib,itertools,json,re

P=Path(__file__).resolve().parent;R=P.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((P/'result.json').read_text())
for name,digest in r['hashes'].items():assert sha(R/name)==digest
for base in [P.parent,R/'experiments/formulaic_source']:
    audit=json.loads((base/'check.json').read_text());assert audit['status']=='PASS'
    assert sha(base/'result.json')==audit['result_sha256']
    assert sha(base/'check.py')==audit['checker_sha256']
prior=json.loads((P.parent/'result.json').read_text())
qp=json.loads((R/'experiments/formulaic_source/result.json').read_text())
full=json.loads((R/'data/corpus.json').read_text())['full'];assert sum(map(len,full.values()))==1036
PN=['E1','W1','E2'];QN=['W2','E3','W3','E4','W4','E5'];Q3={'E4','W4','E5'}

def rules(a,b,same):
    out=[]
    for i in range(1,len(a)):
        for j in range(i+1 if same else 1,len(b)):
            la={};lb={}
            for k in range(min(len(a)-i+1,len(b)-j+1)):
                x,y=a[i-1+k],b[j-1+k]
                if la.get(x,-1)!=lb.get(y,-1):out.append([i,j,k]);break
                la[x]=k;lb[y]=k
    return sorted(out,key=lambda x:(x[2],x[0],x[1]))

def inspect(text,raw,ps,qs,saved):
    assert not saved['limited'];names=list(raw);cache={};predicates={}
    def conflict(a,pa,b,pb):
        if names.index(a)>names.index(b):a,pa,b,pb=b,pb,a,pa
        key=f'{a}:{pa}/{b}:{pb}'
        if key in predicates:return predicates[key]
        rk=a+'/'+b
        if rk not in cache:cache[rk]=rules(raw[a],raw[b],a==b)
        found=next(([i,j,k] for i,j,k in cache[rk]
                    if all(text[pa+i+t]==text[pb+j+t] for t in range(k))),None)
        predicates[key]=found;return found
    def positions(prefix):return [m.start() for m in re.finditer('(?='+re.escape(prefix)+')',text)]
    expected=[(p,q) for p in ps for q in qs if p['prefix'][:2]==q[:2] and p['prefix'][2]!=q[2]]
    assert len(expected)==len(saved['cases']);all_survivors=[]
    for (p,q),case in zip(expected,saved['cases']):
        assert p==case['p'] and q==case['qprefix'];domains={};kept={}
        for n in QN:
            depth=20 if n in Q3 else 9 if n=='E3' else 5
            values=[s for s in positions(q[:depth]) if s+len(raw[n])<=len(text)]
            if n=='E3':values=[s for s in values if text[s+9]!=q[9]]
            if n in ['W2','W3']:values=[s for s in values if text[s+5]!=q[5]]
            domains[n]=values
            kept[n]=[s for s in values if conflict(n,s,n,s) is None and
                     all(conflict(other,p['starts'][other],n,s) is None for other in PN)]
        assert domains==case['domains'] and kept==case['kept']
        survivors=[]
        for values in itertools.product(*(kept[n] for n in QN)):
            assignment=dict(zip(QN,values))
            if len({text[assignment[n]+20] for n in Q3})!=3:continue
            if text[assignment['W2']+5]==text[assignment['W3']+5]:continue
            if all(conflict(a,assignment[a],b,assignment[b]) is None for a,b in itertools.combinations(QN,2)):
                survivors.append(dict(p=p,qprefix=q,starts=dict(p['starts'],**assignment)))
        assert len(survivors)==case['survivors'];all_survivors.extend(survivors)
    canonical=lambda entries:{json.dumps(e,sort_keys=True) for e in entries}
    assert canonical(all_survivors)==canonical(saved['survivors']) and len(all_survivors)==len(saved['survivors'])
    for key,value in saved['checks'].items():
        a,b=key.split('/');na,pa=a.split(':');nb,pb=b.split(':')
        assert conflict(na,int(pa),nb,int(pb))==value
    for key,manifest in saved['rules_manifest'].items():
        a,b=key.split('/')
        if key not in cache:cache[key]=rules(raw[a],raw[b],a==b)
        assert manifest==dict(count=len(cache[key]),sha256=hashlib.sha256(json.dumps(cache[key],separators=(',',':')).encode()).hexdigest())
    if all(any(not case['kept'][n] for n in QN) for case in saved['cases']):assert saved['nodes']==0
    return {'cases':len(expected),'survivors':len(all_survivors),'checked_pairs':len(saved['checks'])}

old=json.loads((R/'experiments/source_nine_traces/result.json').read_text())['calibration']
cal_source=json.loads((R/'experiments/source_prefix_tree/result.json').read_text())['calibration']['source']
keys=json.loads((R/'experiments/source_word_traces/result.json').read_text())['calibration']
calrows=json.loads((R/'experiments/source_prefix_tree/result.json').read_text())['calibration']['rows']
for n,text in calrows.items():
    positions=[keys['initial'].index(card) for card in range(83)];out=[]
    for ch in text:
        g=keys['permutations'][ch];inverse=[g.index(i) for i in range(83)]
        positions=[inverse[x] for x in positions];out.append(positions.index(0))
    assert out==old['raw'][n]
calibration=inspect(cal_source,old['raw'],[old['p']],old['qprefixes'],r['calibration'])
assert any(x['starts']==old['truth'] for x in r['calibration']['survivors'])
assert rules([1,0,1,0],[1,0,1,0],True)==[]
assert [1,2,2] in rules([1,0,1,2],[1,0,1,2],True)
ps=prior['sources']['holmes']['result']['survivors'];assert len(ps)==12
qs=[x['prefix'] for x in qp['sources']['holmes']['result']['q_complete']];assert len(qs)==41
text=(R/'experiments/formulaic_source/holmes.normalized.txt').read_text()
summary=inspect(text,{n:row[1:] for n,row in full.items()},ps,qs,r['actual'])
receipt={'status':'PASS','summary':summary,'calibration':calibration,'result_sha256':sha(P/'result.json'),
         'checker_sha256':sha(Path(__file__)),
         'prior_receipts':{str((base/'check.json').relative_to(R)):sha(base/'check.json') for base in [P.parent,R/'experiments/formulaic_source']}}
(P/'check.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
