"""Independent literal source, matrix and integer-dual verification; no fitter imports."""
import hashlib,itertools,json,math,random
from collections import Counter
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
read=lambda p:json.loads(p.read_text())

def normalize(row,u,n=83):
    # Fixed token identities on physical cards; no producer ownership dictionary.
    card=list(range(n));token=[None if x==u else x for x in card];current=u
    for t,c in enumerate(row):
        if t:
            assert c!=current and token[c] is not None
            yield token[c]
        token[current],token[c]=token[c],None
        current=c

def score_matrix(streams,labels):
    T=max(map(len,streams));columns=[Counter(ss[t] for ss in streams if t<len(ss)) for t in range(T)]
    scale=math.lcm(*(sum(columns[t].values())*sum(columns[t+1].values()) for t in range(T-1)))
    C=[]
    for x in labels:
        C.append([sum(scale//(sum(columns[t].values())*sum(columns[t+1].values()))*columns[t+1][x]*columns[t][y] for t in range(T-1)) for y in labels])
    return C,scale

def orbit_support(streams,G):
    active=set()
    for ss in streams:
        for t,x in enumerate(ss):
            for _ in range(t):x=G[x]
            active.add(x)
    return sorted(active)

def dual_check(C,q,du,dv):
    n=len(C);assert sorted(q)==list(range(n)) and len(du)==len(dv)==n
    assert all(du[i]+dv[j]<=-C[i][j] for i in range(n) for j in range(n))
    assert sum(du)+sum(dv)==-sum(C[i][q[i]] for i in range(n))

def main():
    report=read(P/'report.json');inputs=read(P/'inputs.json')
    for name,d in report['bindings'].items():assert sha(ROOT/name)==d
    before=(P/'run_before_iv_fix.py').read_text();after=(P/'run.py').read_text();assert after==before.replace('    if h!=u:own[u]=own.pop(h)\n','    if h!=u:own[u]=own.pop(h)\n    top=h\n')
    corpus=read(ROOT/'data/corpus.json');lengths=[len(corpus['full'][n]) for n in corpus['names']];assert sum(lengths)==1036
    cells=0;datasets=[]
    for src in inputs['sources']:
        seed=src['seed'];rng=random.Random(seed);deck=list(range(83));rng.shuffle(deck);R=list(range(82));rng.shuffle(R);S=sorted(rng.sample(range(82),30));assert [deck,R,S]==[src['C'],src['R'],src['S']]
        assert digest([deck,R,S])==src['key_sha256'];rows=[]
        G=[None]*83
        for i,x in enumerate(deck[1:]):G[x]=deck[R[i]+1]
        assert G==src['G'] and sorted(deck[s+1] for s in S)==src['A']
        for N,expected,selected in zip(lengths,src['rows'],src['selected']):
            h=rng.randrange(83);ss=[rng.choice(S) for _ in range(N-1)];assert ss==selected
            positions={c:i for i,c in enumerate(deck)}
            def swap_top(c):
                p=positions[c];top=next(x for x in positions if positions[x]==0);positions[c]=0;positions[top]=p
            swap_top(h);row=[h]
            for s in ss:
                c=next(x for x in positions if positions[x]==s+1);row.append(c);swap_top(c)
                positions={x:(0 if p==0 else R[p-1]+1) for x,p in positions.items()}
            assert row==expected;rows.append(row);cells+=len(ss)
            assert set(orbit_support([list(normalize(row,deck[0]))],G))<=set(src['A'])
        pi=list(range(83));random.Random(src['pi_seed']).shuffle(pi);assert pi==src['pi'];controls=[];rngc=random.Random(src['control_seed'])
        for row,controlled in zip(rows,src['control']):
            ss=list(normalize(row,deck[0]));cut=2*len(row)//3-1;pre=ss[:cut];suf=ss[cut:];rngc.shuffle(pre);rngc.shuffle(suf)
            assert controlled[0]==row[0] and list(normalize(controlled,deck[0]))==pre+suf
            assert Counter(ss[:cut])==Counter(list(normalize(controlled,deck[0]))[:cut]);controls.append(controlled)
        datasets.extend([(f'source{seed}',rows),(f'global{src["pi_seed"]}',[[pi[x] for x in r] for r in rows]),(f'control{src["control_seed"]}',controls)])
    assert inputs['datasets']==[dict(name=name,rows=rows) for name,rows in datasets]
    matrices=0;diagnostics=[]
    for (name,rows),fit in zip(datasets,report['fits']):
        assert fit['name']==name;res=fit['result'];assert res['status']=='FINISHED' and len(res['heads'])==83
        for u,k in enumerate(res['heads']):
            assert k['head']==u;labels=[x for x in range(83) if x!=u];G=k['G'];assert G[u] is None and sorted(G[x] for x in labels)==labels
            ss=[list(normalize(r[:2*len(r)//3],u)) for r in rows];C,scale=score_matrix(ss,labels);assert digest(C)==k['matrix_sha256'] and scale==k['scale'];q=[labels.index(G[x]) for x in labels];dual_check(C,q,k['dual_u'],k['dual_v']);assert k['score']==sum(C[i][q[i]] for i in range(82));assert orbit_support(ss,G)==k['A'];assert digest([u,G,k['A']])==k['key_sha256'];matrices+=1
        selected=min(range(83),key=lambda i:(len(res['heads'][i]['A']),-res['heads'][i]['score'],i));assert selected==res['selected'];k=res['heads'][selected];G=k['G'];ok=total=0
        for row in rows:
            for t,x in enumerate(normalize(row,k['head'])):
                if t<2*len(row)//3-1:continue
                for _ in range(t):x=G[x]
                total+=1;ok+=x in k['A']
        assert [ok,total]==res['suffix'] and total==348
        source=inputs['sources'][0 if '198001' in name or '198101' in name or '198201' in name else 1];truth=source['G'];trueu=source['C'][0]
        if name.startswith('global'):
            pi=source['pi'];tr=[None]*83
            for x,y in enumerate(truth):
                if y is not None:tr[pi[x]]=pi[y]
            truth=tr;trueu=pi[trueu]
        # Post-fit diagnostics only, never candidate selection/gate rescue.
        if not name.startswith('control'):
            truehead=res['heads'][trueu];diagnostics.append(dict(name=name,true_head=trueu,selected_head=k['head'],selected_support=len(k['A']),true_head_support=len(truehead['A']),true_head_edges_correct=sum(truehead['G'][x]==truth[x] for x in range(83) if x!=trueu),selected_suffix=[ok,total]))
    for src in inputs['sources']:
        f=next(f['result'] for f in report['fits'] if f['name']==f'source{src["seed"]}');g=next(f['result'] for f in report['fits'] if f['name']==f'global{src["pi_seed"]}');assert all(f['heads'][u]['score']==g['heads'][src['pi'][u]]['score'] for u in range(83))
    # Independent exhaustive ideal theorem at m<=4, without assignment code.
    ideal=0
    for m in range(1,5):
        perms=list(itertools.permutations(range(m)))
        for G in perms:
            for bits in range(1<<m):
                B=[]
                for t in range(m+2):
                    row=[]
                    for x in range(m):
                        y=x
                        for _ in range(t):y=G[y]
                        row.append((bits>>y)&1)
                    B.append(row)
                scores={q:sum(B[t+1][x]*B[t][q[x]] for t in range(m+1) for x in range(m)) for q in perms};best=max(scores.values());assert scores[G]==best
                for q,score in scores.items():
                    if score==best:assert all(B[t+1][x]==B[t][q[x]] for t in range(m+1) for x in range(m))
                ideal+=1
    assert ideal==report['ideal_cases']==442 and report['assignment_tiny_cases']==72
    gate=all(len(f['result']['heads'][f['result']['selected']]['A'])<=30 for f in report['fits'] if not f['name'].startswith('control'))
    assert not gate and report['status']=='SOURCE_GATE_FAILED' and report['actual_jobs']=='UNRUN_FAILED_SOURCE_GATE'
    bad=report['fits'][0]['result']['heads'][0];labels=[x for x in range(83) if x!=0];ss=[list(normalize(r[:2*len(r)//3],0)) for r in datasets[0][1]];C,_=score_matrix(ss,labels);q=[labels.index(bad['G'][x]) for x in labels]
    broken=bad['dual_u'][:];broken[0]+=1
    try:dual_check(C,q,broken,bad['dual_v'])
    except AssertionError:pass
    else:raise AssertionError('damaged dual admitted')
    out=dict(status='PASS_SOURCE_ESTIMATOR_FAILURE_AUDIT',source_body_cells=cells,integer_assignment_certificates=matrices,ideal_exhaustive_cases=ideal,negative_dual_checks=1,postfit_diagnostics=diagnostics,report_sha256=sha(P/'report.json'),checker_sha256=sha(Path(__file__)),scope='Finite estimator gate failure, not arbitrary-reserve exclusion. Exact ideal theorem does not imply finite recovery.')
    (P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
