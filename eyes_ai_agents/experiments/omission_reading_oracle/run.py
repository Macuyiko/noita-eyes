import hashlib,itertools,json,time
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()

def conditions(rows,plain,U,L):
    edges=set()
    for row,text in zip(rows,plain):
        if text[0]!=U[row[0]]:return None
        for a,b,p in zip(row,row[1:],text[1:]):
            if p not in (U[b],L[b]):return None
            if U[b]==L[b]:continue
            edges.add((b,a) if p==U[b] else (a,b))
    return edges

def order_search(rows,plain,U,L,wrong=None,limit=1000000,seconds=30):
    started=time.monotonic();n=len(U);edges=conditions(rows,plain,U,L)
    if edges is None:return dict(status='UNSAT_READING',nodes=0,seconds=time.monotonic()-started)
    parents=[0]*n
    for a,b in edges:parents[b]|=1<<a
    bad=set(wrong or []); memo=set();nodes=0;path=[];answer=None;capped=False
    allbits=(1<<n)-1
    def dfs(mask,last,haswrong):
        nonlocal nodes,answer,capped
        nodes+=1
        if nodes>limit or (nodes%1024==0 and time.monotonic()-started>=seconds):capped=True;return False
        if mask==allbits:
            if wrong is None or haswrong:answer=list(path);return True
            return False
        state=(mask,last,haswrong)
        if state in memo:return False
        for c in range(n):
            if mask>>c&1 or parents[c]&~mask:continue
            if last>=0 and U[last]!=L[c]:continue
            # A wrong comparison (a,b) is satisfied once a precedes b.
            nowwrong=haswrong or any(b==c and mask>>a&1 for a,b in bad)
            path.append(c)
            if dfs(mask|1<<c,c,nowwrong):return True
            path.pop()
            if capped:return False
        memo.add(state);return False
    dfs(0,-1,False)
    return dict(status='SAT' if answer is not None else ('UNKNOWN_LIMIT' if capped else 'UNSAT_EXHAUSTED'),C=answer,nodes=nodes,seconds=time.monotonic()-started,edges=sorted(map(list,edges)),key_sha256=sha(dump(answer)) if answer is not None else None)

def physical(rows,C,U):
    F=[U[c] for c in C];result=[]
    for row in rows:
        prev=None;out=[]
        for c in row:
            available=C if prev is None else [x for x in C if x!=prev]
            out.append(F[available.index(c)]);prev=c
        result.append(out)
    return result

def tiny_checks():
    total=0
    for n in (3,4,5):
        C=list(range(n-1,-1,-1))
        for F in ([i%2 for i in range(n)],[0]*n):
            U=[0]*n;L=[0]*n
            for i,c in enumerate(C):U[c]=F[i];L[c]=F[i-1]
            rows=[[i for i in range(n)]+[0,1]];plain=physical(rows,C,U)
            edges=conditions(rows,plain,U,L);admitted=[];literal=[]
            for perm in itertools.permutations(range(n)):
                q={c:i for i,c in enumerate(perm)}
                if all(q[a]<q[b] for a,b in edges) and all(U[a]==L[b] for a,b in zip(perm,perm[1:])):admitted.append(perm)
                if all(U[a]==L[b] for a,b in zip(perm,perm[1:])) and physical(rows,list(perm),U)==plain:literal.append(perm)
                total+=1
            assert admitted==literal and admitted
            got=order_search(rows,plain,U,L);assert got['status']=='SAT' and tuple(got['C'])==admitted[0]
            # Search for a deliberately contradictory precedence direction.
            a,b=next(iter(edges)) if edges else (0,1)
            test=order_search(rows,plain,U,L,wrong=[(b,a)])
            exists=any(p.index(b)<p.index(a) for p in admitted)
            assert (test['status']=='SAT')==exists
            damaged=[list(x) for x in plain];damaged[0][1]=99
            assert order_search(rows,damaged,U,L)['status']=='UNSAT_READING'
    return total

def main():
    tiny=tiny_checks();raw=(ROOT/'data/corpus.json').read_bytes()
    assert sha(raw)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus=json.loads(raw)['full'];assert sum(map(len,corpus.values()))==1036
    priorpath=ROOT/'experiments/omission_block_moves/result.json';priorraw=priorpath.read_bytes();prior=json.loads(priorraw)
    result=dict(corpus_sha256=sha(raw),prior_sha256=sha(priorraw),code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()),tiny_orders=tiny,cases=[],terminal=False)
    def save():(P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    save()
    for lang,plants in prior['plants'].items():
        for index,p in enumerate(plants):
            for renamed in (False,True):
                rename=lambda c:(17*c+7)%83 if renamed else c
                C=list(map(rename,p['C']));rows=[list(map(rename,row)) for row in p['rows']];plain=p['plaintext'];F=p['F'];U=[0]*83;L=[0]*83
                for i,c in enumerate(C):U[c]=F[i];L[c]=F[i-1]
                assert physical(rows,C,U)==plain
                train=[r[:2*len(r)//3] for r in rows];tp=[r[:2*len(r)//3] for r in plain]
                fit=order_search(train,tp,U,L)
                case=dict(lang=lang,index=index,renamed=renamed,input_sha256=sha(dump(rows)),reading_sha256=sha(dump([U,L])),training_plaintext_sha256=sha(dump(tp)),fit=fit)
                if fit['status']=='SAT':
                    decoded=physical(rows,fit['C'],U);right=0;bad=[]
                    for row,text,pred in zip(rows,plain,decoded):
                        cut=2*len(row)//3;assert pred[:cut]==text[:cut]
                        right+=sum(a==b for a,b in zip(pred[cut:],text[cut:]))
                        for t in range(cut,len(row)):
                            a,b=row[t-1:t+1];v=text[t]
                            assert v in (U[b],L[b])
                            if U[b]!=L[b]:bad.append((a,b) if v==U[b] else (b,a))
                    case.update(decoded=decoded,suffix_correct=right,suffix_total=348,true_order_equal=fit['C']==C)
                    # Post-freeze diagnostic uses reserve truth; never replaces fit.
                    case['wrong_suffix_diagnostic']=order_search(train,tp,U,L,wrong=bad)
                    if case['wrong_suffix_diagnostic']['status']=='SAT':
                        dd=physical(rows,case['wrong_suffix_diagnostic']['C'],U)
                        case['diagnostic_decoded']=dd
                        assert any(a[2*len(a)//3:]!=b[2*len(b)//3:] for a,b in zip(dd,plain))
                result['cases'].append(case);save()
                print(lang,index,'renamed',renamed,fit['status'],'nodes',fit['nodes'],'reserve',case.get('suffix_correct'),'badorder',case.get('wrong_suffix_diagnostic',{}).get('status'),flush=True)
    result['terminal']=True;save()
if __name__=='__main__':main()
