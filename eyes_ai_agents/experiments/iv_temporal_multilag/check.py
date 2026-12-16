"""Independent source reconstruction and complete local-neighborhood audit."""
import hashlib,itertools,json,math,random
from collections import Counter
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
read=lambda p:json.loads(p.read_text())

def normalize(row,u):
    token=[None if x==u else x for x in range(83)];current=u;out=[]
    for i,c in enumerate(row):
        if i:assert c!=current and token[c] is not None;out.append(token[c])
        token[current],token[c]=token[c],None;current=c
    return out

def matrices(streams,labels):
    T=max(map(len,streams));counts=[Counter(s[t] for s in streams if t<len(s)) for t in range(T)];D=np.array([[c[x] for x in labels] for c in counts],dtype=np.int64);n=[sum(c.values()) for c in counts];scale=math.lcm(*(n[t]*n[t+l] for l in range(1,9) for t in range(T-l)));C=[]
    for l in range(1,9):
        w=np.array([scale//(n[t]*n[t+l]) for t in range(T-l)],dtype=np.int64);C.append((D[l:].T*w)@D[:-l])
    return np.array(C),scale

def score_batch(C,perms):
    # Compose powers in the reverse order from the producer.
    powers=np.tile(np.arange(perms.shape[1]),(len(perms),1));result=np.zeros(len(perms),dtype=np.int64)
    for layer in C:
        powers=np.take_along_axis(powers,perms,axis=1)
        for x in range(perms.shape[1]):result+=layer[x,powers[:,x]]
    return result.tolist()

def support(streams,G):
    out=set()
    for s in streams:
        for t,x in enumerate(s):
            for _ in range(t):x=G[x]
            out.add(x)
    return sorted(out)

def preflight_audit(expected):
    rng=random.Random(199900);receipts=[]
    for i in range(64):
        m=2+i%5;L=1+i%8;C=[[[rng.randrange(10) for y in range(m)] for x in range(m)] for l in range(L)];g=list(range(m));rng.shuffle(g);pairs=list(itertools.combinations(range(m),2));perms=[];scores=[]
        for a,b in pairs:
            q=g[:];q[a],q[b]=q[b],q[a];perms.append(q);total=0
            for l in range(1,L+1):
                for x in range(m):
                    y=x
                    for _ in range(l):y=q[y]
                    total+=C[l-1][x][y]
            scores.append(total)
        assert score_batch(np.array(C),np.array(perms))==scores;receipts.append([C,g,pairs,scores])
    assert digest(receipts)==expected['batch_digest'] and expected['batch_cases']==64
    ideal=0
    for m in range(1,5):
        perms=list(itertools.permutations(range(m)))
        for G in perms:
            for bits in range(1<<m):
                B=[]
                for t in range(m+10):
                    row=[]
                    for x in range(m):
                        y=x
                        for _ in range(t):y=G[y]
                        row.append((bits>>y)&1)
                    B.append(row)
                C=np.array([[[sum(B[t+l][x]*B[t][y] for t in range(len(B)-l)) for y in range(m)] for x in range(m)] for l in range(1,9)]);allscore=score_batch(C,np.array(perms));assert allscore[perms.index(G)]==max(allscore)
                for l in range(1,9):
                    q=[]
                    for x in range(m):
                        y=x
                        for _ in range(l):y=G[y]
                        q.append(y)
                    assert sum(C[l-1,x,q[x]] for x in range(m))==max(sum(C[l-1,x,p[x]] for x in range(m)) for p in perms)
                ideal+=1
    assert ideal==expected['ideal_cases']==442 and expected['assignment_cases']==72

def main():
    r=read(P/'report.json');inputs=read(P/'inputs.json');assert np.__version__==r['numpy_version']=='2.5.4' and sha(np._core._multiarray_umath.__file__)==r['numpy_binary_sha256']
    for name,d in r['bindings'].items():assert sha(ROOT/name)==d
    preflight_audit(r['calibration']);corpus=read(ROOT/'data/corpus.json');lengths=[len(corpus['full'][n]) for n in corpus['names']];assert sum(lengths)==1036;datasets=[];cells=0
    for src in inputs['sources']:
        rng=random.Random(src['seed']);deck=list(range(83));rng.shuffle(deck);R=list(range(82));rng.shuffle(R);S=sorted(rng.sample(range(82),30));assert [deck,R,S]==[src['C'],src['R'],src['S']] and digest([deck,R,S])==src['key_sha256'];G=[None]*83
        for i,x in enumerate(deck[1:]):G[x]=deck[R[i]+1]
        assert G==src['G'] and sorted(deck[s+1] for s in S)==src['A'];rows=[]
        for N,expected,selectors in zip(lengths,src['rows'],src['selected']):
            h=rng.randrange(83);selected=[rng.choice(S) for _ in range(N-1)];assert selected==selectors;positions={c:i for i,c in enumerate(deck)}
            def swap(c):
                top=next(x for x,p in positions.items() if p==0);positions[top],positions[c]=positions[c],0
            swap(h);row=[h]
            for s in selected:
                c=next(x for x,p in positions.items() if p==s+1);row.append(c);swap(c);positions={x:(0 if p==0 else 1+R[p-1]) for x,p in positions.items()}
            assert row==expected;rows.append(row);cells+=len(selected);assert set(support([normalize(row,deck[0])],G))<=set(src['A'])
        pi=list(range(83));random.Random(src['pi_seed']).shuffle(pi);assert pi==src['pi'];rngc=random.Random(src['control_seed']);controls=[]
        for row,controlled in zip(rows,src['control']):
            ss=normalize(row,deck[0]);cut=2*len(row)//3-1;pre=ss[:cut];suf=ss[cut:];rngc.shuffle(pre);rngc.shuffle(suf);assert controlled[0]==row[0] and normalize(controlled,deck[0])==pre+suf;controls.append(controlled)
        datasets.extend([dict(name=f'source{src["seed"]}',head=deck[0],rows=rows),dict(name=f'global{src["pi_seed"]}',head=pi[deck[0]],rows=[[pi[x] for x in row] for row in rows]),dict(name=f'control{src["control_seed"]}',head=deck[0],rows=controls)])
    assert inputs['datasets']==datasets;total_neighbors=total_moves=total_states=0;diagnostics=[];saved_bad=None
    for d,entry in zip(datasets,r['fits']):
        assert entry['name']==d['name'];res=entry['result'];u=d['head'];assert res['head']==u;labels=[x for x in range(83) if x!=u];ss=[normalize(row[:2*len(row)//3],u) for row in d['rows']];C,scale=matrices(ss,labels);assert scale==res['scale'] and digest(C.tolist())==res['matrix_sha256'];states=res['states'];q=[labels.index(states[0]['G'][x]) for x in labels];du=res['initial_dual_u'];dv=res['initial_dual_v'];assert all(du[i]+dv[j]<=-int(C[0,i,j]) for i in range(82) for j in range(82));assert sum(du)+sum(dv)==-sum(int(C[0,i,q[i]]) for i in range(82))
        for k in states:
            G=k['G'];assert G[u] is None and sorted(G[x] for x in labels)==labels;assert support(ss,G)==k['A'];assert digest([u,G,k['A']])==k['key_sha256'];g=[labels.index(G[x]) for x in labels];assert score_batch(C,np.array([g]))[0]==k['score'];total_states+=1
        accepted=0
        for j,batch in enumerate(res['batches']):
            assert batch['step']==j;q=[labels.index(states[j]['G'][x]) for x in labels];pairs=list(itertools.combinations(range(82),2));perms=np.tile(q,(len(pairs),1))
            for row,(a,b) in enumerate(pairs):perms[row,a],perms[row,b]=perms[row,b],perms[row,a]
            values=score_batch(C,perms);which=max(range(len(values)),key=lambda i:(values[i],-i));best=values[which];assert len(values)==batch['candidate_count']==3321 and digest(values)==batch['scores_sha256'];assert list(pairs[which])==batch['best_pair'] and best==batch['best_score'];assert batch['accepted']==(best>states[j]['score']);total_neighbors+=len(values)
            if batch['accepted']:
                assert [labels.index(states[j+1]['G'][x]) for x in labels]==perms[which].tolist();accepted+=1
            else:assert j==len(res['batches'])-1 and res['status']=='LOCAL_MAXIMUM'
            if saved_bad is None:saved_bad=(values,batch['scores_sha256'])
        assert accepted==len(states)-1 and accepted<=64;total_moves+=accepted
        assert res['status']=='LOCAL_MAXIMUM' and not res['batches'][-1]['accepted']
        selected=min(range(len(states)),key=lambda i:(len(states[i]['A']),-states[i]['score'],i));assert selected==res['selected'];key=states[selected];ok=total=0
        for row in d['rows']:
            for t,x in enumerate(normalize(row,u)):
                if t<2*len(row)//3-1:continue
                for _ in range(t):x=key['G'][x]
                total+=1;ok+=x in key['A']
        assert [ok,total]==res['suffix'] and total==348
        src=inputs['sources'][0 if d['name'] in ('source199001','global199101','control199201') else 1];truth=src['G']
        if d['name'].startswith('global'):
            truth=[None]*83
            for x,y in enumerate(src['G']):
                if y is not None:truth[src['pi'][x]]=src['pi'][y]
        if not d['name'].startswith('control'):diagnostics.append(dict(name=d['name'],head=u,initial_edges=sum(states[0]['G'][x]==truth[x] for x in labels),selected_edges=sum(key['G'][x]==truth[x] for x in labels),selected_step=selected,selected_support=len(key['A']),suffix=[ok,total]))
    assert r['status']=='CONDITIONAL_GATE_FAILED' and r['unknown_head_jobs']=='UNRUN_FAILED_CONDITIONAL_GATE' and r['actual_jobs']=='UNRUN'
    damaged=saved_bad[0][:];damaged[0]+=1;assert digest(damaged)!=saved_bad[1]
    out=dict(status='PASS_CONDITIONAL_MULTILAG_FAILURE_AUDIT',source_body_cells=cells,initial_assignment_duals=6,states=total_states,accepted_moves=total_moves,complete_neighbors_checked=total_neighbors,batch_preflight_cases=64,ideal_cases=442,negative_batch_digest_checks=1,postfit_diagnostics=diagnostics,report_sha256=sha(P/'report.json'),checker_sha256=sha(Path(__file__)),scope='Supplied true head, failed unknown G/A finite-source estimator only; no arbitrary-reserve exclusion or target fit.')
    (P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
