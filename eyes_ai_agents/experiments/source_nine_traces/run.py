import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();PN=['E1','W1','E2'];QN=['W2','E3','W3','E4','W4','E5'];Q3={'E4','W4','E5'}
def positions(text,prefix):
    p=text.find(prefix);out=[]
    while p>=0:out.append(p);p=text.find(prefix,p+1)
    return out
def raw_rules(raw,a,b):
    output=[]
    for i in range(1,len(raw[a])):
        for j in range(i+1 if a==b else 1,len(raw[b])):
            ab={};ba={}
            for k,(x,y) in enumerate(zip(raw[a][i-1:],raw[b][j-1:])):
                if (x in ab and ab[x]!=y) or (y in ba and ba[y]!=x):output.append([i,j,k]);break
                ab[x]=y;ba[y]=x
    return sorted(output,key=lambda x:(x[2],x[0],x[1]))
class Budget(Exception):pass
def search(text,raw,ptriples,qprefixes):
    names=list(raw);rules={};checks={};cases=[];survivors=[];nodes=0;limited=False
    def pair(a,pa,b,pb):
        if names.index(a)>names.index(b):a,pa,b,pb=b,pb,a,pa
        key=f'{a}:{pa}/{b}:{pb}'
        if key not in checks:
            if len(checks)>=1_000_000:raise Budget()
            rk=a+'/'+b
            if rk not in rules:rules[rk]=raw_rules(raw,a,b)
            checks[key]=next(([i,j,k] for i,j,k in rules[rk] if text[pa+i:pa+i+k]==text[pb+j:pb+j+k]),None)
        return checks[key]
    try:
        for pentry in ptriples:
            for prefix in qprefixes:
                if pentry['prefix'][:2]!=prefix[:2] or pentry['prefix'][2]==prefix[2]:continue
                fixed=pentry['starts'];domains={};kept={}
                for n in QN:
                    dep=20 if n in Q3 else 9 if n=='E3' else 5
                    domain=[s for s in positions(text,prefix[:dep]) if s+len(raw[n])<=len(text)]
                    if n=='E3':domain=[s for s in domain if text[s+9]!=prefix[9]]
                    if n in ['W2','W3']:domain=[s for s in domain if text[s+5]!=prefix[5]]
                    domains[n]=domain
                    kept[n]=[s for s in domain if pair(n,s,n,s) is None and all(pair(p,fixed[p],n,s) is None for p in PN)]
                case=dict(p=pentry,qprefix=prefix,domains=domains,kept=kept,survivors=0)
                cases.append(case)
                if any(not kept[n] for n in QN):continue
                order=sorted(QN,key=lambda n:(len(kept[n]),QN.index(n)))
                def visit(index,chosen):
                    nonlocal nodes
                    nodes+=1
                    if nodes>1_000_000:raise Budget()
                    if index==len(order):survivors.append(dict(p=pentry,qprefix=prefix,starts=dict(fixed,**chosen)));case['survivors']+=1;return
                    n=order[index]
                    for s in kept[n]:
                        if n in Q3 and any(other in Q3 and text[s+20]==text[pos+20] for other,pos in chosen.items()):continue
                        if n in ['W2','W3'] and any(other in ['W2','W3'] and text[s+5]==text[pos+5] for other,pos in chosen.items()):continue
                        if all(pair(other,pos,n,s) is None for other,pos in chosen.items()):visit(index+1,dict(chosen,**{n:s}))
                visit(0,{})
    except Budget:limited=True
    manifest={key:dict(count=len(value),sha256=hashlib.sha256(json.dumps(value,separators=(',',':')).encode()).hexdigest()) for key,value in rules.items()}
    return dict(cases=cases,checks=checks,rules_manifest=manifest,survivors=survivors,nodes=nodes,limited=limited)
def main():
    pp=P.parent/'source_prefix_tree/result.json';wp=P.parent/'source_word_traces/result.json'
    old=json.loads(pp.read_text(encoding='utf-8'));word=json.loads(wp.read_text(encoding='utf-8'))
    # Reused supplied physical keys; all9source passages encoded here.
    rows=old['calibration']['rows'];caltext=old['calibration']['source'];keys=word['calibration'];calraw={};truth={};s=0
    for n,plain in rows.items():
        truth[n]=s;s+=len(plain)+2;deck=keys['initial'][:];emitted=[]
        for ch in plain:deck=[deck[i] for i in keys['permutations'][ch]];emitted.append(deck[0])
        calraw[n]=emitted
    ptriple=dict(prefix=rows['E1'][:24],starts={n:truth[n] for n in PN})
    qprefixes=[x['prefix'] for x in old['calibration']['positive']['q_complete']]
    calibration=search(caltext,calraw,[ptriple],qprefixes)
    assert not calibration['limited'] and any(x['starts']==truth for x in calibration['survivors'])
    cp=R/'data/corpus.json';assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    c=json.loads(cp.read_text())['full'];assert sum(map(len,c.values()))==1036;raw={n:a[1:] for n,a in c.items()}
    sources={};receipts={}
    for mode in ['fi_letters','fi_space']:
        path=R/old['normalized'][mode]['path'];assert sha(path)==old['normalized'][mode]['sha256'];text=path.read_text(encoding='utf-8')
        sources[mode]=search(text,raw,word['sources'][mode]['survivors'],[x['prefix'] for x in old['sources'][mode]['q_complete']]);receipts[mode]=dict(path=str(path.relative_to(R)),sha256=sha(path))
    result=dict(corpus_sha256=sha(cp),code_sha256=sha(Path(__file__)),plan_sha256=sha(P/'PLAN.md'),prefix_result_sha256=sha(pp),word_result_sha256=sha(wp),normalized=receipts,calibration=dict(raw=calraw,truth=truth,p=ptriple,qprefixes=qprefixes,result=calibration),sources=sources)
    (P/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({mode:dict(cases=len(value['cases']),checks=len(value['checks']),nodes=value['nodes'],survivors=len(value['survivors']),limited=value['limited'],kept=[{n:len(p) for n,p in case['kept'].items()} for case in value['cases']]) for mode,value in sources.items()}))
if __name__=='__main__':main()
