import copy,hashlib,itertools,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def inspect(rows,h,prefix):
    count=0;out=[]
    for name,row in rows.items():
        end=2*len(row)//3 if prefix else len(row);matches=[]
        for d in range(1,end-h):
            if d%83 not in (1,82):continue
            count+=end-h-d
            for u in range(h,end-d):
                if row[u]==row[u+d]:matches.append({'panel':name,'u':u,'t':u+d,'lag':d,'value':row[u]})
        out+=sorted(matches,key=lambda x:(x['u'],x['t']))
    return {'h':h,'scope':'prefix' if prefix else 'full','comparisons':count,'matches':out,'status':'EXCLUDED_HARD_SUPPORT_GUARANTEE' if out else 'UNKNOWN_NO_COUNTEREXAMPLE'}
def tiny():
    masks=pairs=physical=0
    for n in (3,5,7):
        for a in range(1,n):
            for mask in range(1,1<<n):
                shifted=((mask<<a)|(mask>>(n-a)))&((1<<n)-1);hard=not mask&shifted;S=[i for i in range(n) if mask>>i&1];adjacent=[];masks+=1
                for p in S:
                    for q in S:
                        adjacent.append((q+a)%n==p)
                        for d in (1,n-1,n+1):assert not hard or (q+a*d)%n!=p;pairs+=1
                assert hard==(not any(adjacent))
                if n<=5 and hard:
                    for C in itertools.permutations(range(n)):
                        for beta in range(n):
                            for p in S:
                                for q in S:assert C[(p+beta)%n]!=C[(q+beta+a)%n];physical+=1
    return {'support_cases':masks,'code_pair_lag_cases':pairs,'physical_adjacent_pairs':physical}
def verify_plants(plants,lengths):
    cells=0;comparisons=0;assert len(plants)==16
    for i,p in enumerate(plants):
        K=26 if i%2==0 else 37;rng=random.Random(155001+i);a=rng.randrange(1,83);q=list(range(83));rng.shuffle(q);beta=[rng.randrange(83) for _ in lengths];slack=83-2*K;bars=sorted(rng.sample(range(slack+K-1),K-1));bounds=[-1]+bars+[slack+K-1];gaps=[bounds[j+1]-bounds[j]+1 for j in range(K)];at=rng.randrange(83);T=[]
        for gap in gaps:T.append(at);at=(at+gap)%83
        S=sorted((a*v)%83 for v in T);assert p['seed']==155001+i and p['K']==K and p['a']==a and p['q']==q and p['beta']==beta and p['gaps']==gaps and p['T']==T and p['S']==S and all((v+a)%83 not in S for v in S) and p['key_sha256']==digest([a,q,beta,S]);C=sorted(range(83),key=lambda v:q[v]);assert list(p['raw'])==list(lengths)
        for m,(name,n) in enumerate(lengths.items()):
            wheel=C[beta[m]:]+C[:beta[m]];assert len(p['codes'][m])==len(p['raw'][name])==n
            for j in range(n):code=rng.choice(S);assert p['codes'][m][j]==code and p['raw'][name][j]==wheel[code];wheel=wheel[a:]+wheel[:a];cells+=1
        for h in (0,1):
            for prefix in (True,False):case=inspect(p['raw'],h,prefix);assert not case['matches'];comparisons+=case['comparisons']
    return cells,comparisons
def verify_actual(cases,rows):
    assert cases==[inspect(rows,h,prefix) for h in (0,1) for prefix in (True,False)]
    assert [c['comparisons'] for c in cases]==[695,1605,684,1578] and all(not cases[i]['matches'] for i in (0,2))
    expected=[{'panel':'E3','u':20,'t':102,'lag':82,'value':47},{'panel':'W3','u':13,'t':97,'lag':84,'value':48},{'panel':'W3','u':24,'t':108,'lag':84,'value':11}];assert cases[1]['matches']==cases[3]['matches']==expected
    # z=q(raw)-beta ranges over every possible residue. No key is fitted.
    algebra=0
    for c in expected:
        assert rows[c['panel']][c['u']]==rows[c['panel']][c['t']]==c['value'] and c['t']-c['u']==c['lag']
        for a in range(1,83):
            for z in range(83):left=(z-a*c['u'])%83;right=(z-a*c['t'])%83;assert (right-left)%83 in (a,(-a)%83);algebra+=1
    return algebra
def main():
    r=json.loads((P/'report.json').read_text());rows=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert r['corpus_sha256']==sha(ROOT/'data/corpus.json') and r['protocol_sha256']==sha(P/'PROTOCOL.md') and r['producer_sha256']==sha(P/'run.py') and r['actual_cells']==sum(map(len,rows.values()))==1036 and r['preflight']==tiny();cells,plantcomparisons=verify_plants(r['plants'],{k:len(v) for k,v in rows.items()});algebra=verify_actual(r['actual'],rows);assert len(r['controls'])==16
    for i,c in enumerate(r['controls']):
        rename=list(range(83));random.Random(155100+i).shuffle(rename);raw={k:[rename[v] for v in row] for k,row in rows.items()};assert c['rename']==rename and c['raw_sha256']==digest(raw) and c['cases']==[inspect(raw,h,prefix) for h in (0,1) for prefix in (True,False)]
        for actual,control in zip(r['actual'],c['cases']):assert control['matches']==[dict(x,value=rename[x['value']]) for x in actual['matches']]
    damages=0
    for mode in range(3):
        bad=copy.deepcopy(r['actual'])
        if mode==0:bad[1]['matches'][0]['value']+=1
        elif mode==1:bad[1]['h']=1
        else:bad[1]['matches'][0]['t']-=1
        try:verify_actual(bad,rows)
        except AssertionError:damages+=1
    assert damages==3;out={'status':'PASS_SCOPED_HARD_NODOUBLE_PROGRESSIVE_EXCLUSION','full_certificates':r['actual'][1]['matches'],'regimes_excluded':[0,1],'prefix_counterexamples':0,'actual_pair_comparisons':sum(c['comparisons'] for c in r['actual']),'actual_plus_control_pair_comparisons':17*sum(c['comparisons'] for c in r['actual']),'universal_step_and_qbase_pair_checks':algebra,'planted_physical_cells':cells,'planted_pair_comparisons':plantcomparisons,'tiny':r['preflight'],'damage_cases':damages,'report_sha256':sha(P/'report.json'),'producer_sha256':sha(P/'run.py'),'checker_sha256':sha(Path(__file__)),'scope':'Exact full-corpus contradiction only for nonzero constant-step83 progressive permutation/support whose S itself forbids adjacent repeats for ALLallowed codepairs; no arbitraryS/controlledcarrier/variableclock/othercipher/language exclusion. Full suffix exposed and used, not forecast.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
