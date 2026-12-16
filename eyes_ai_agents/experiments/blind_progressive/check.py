"""Independent source replay, complete first-model semantics and result audit."""
import collections,copy,gzip,hashlib,itertools,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def source_check(d):
    q=d['key']['q'];b=d['key']['beta'];s=set(d['key']['support']);assert sorted(q)==list(range(83)) and q[0]==b[0]==0
    assert len(b)==9 and all(0<=v<83 for v in b) and len(s)<=37
    count=0
    for j,row in enumerate(d['panels']):
        assert all(a!=b for a,b in zip(row,row[1:]))
        for t,c in enumerate(row):assert d['codes'][j][t]==(q[c]-b[j]-t)%83 in s;count+=1
    assert count==1036;return count
def model_check(z,d):
    variables=z['variables'];names={v[0]:i for i,v in enumerate(variables)};assert len(names)==len(variables)==11676 and all(domain==[0,1] for name,domain in variables)
    def idx(s):return names[s]
    def neg(i):return -i-1
    expected=collections.Counter()
    def put(kind,*a):expected[json.dumps([kind,*a],separators=(',',':'))]+=1
    def clause(a):put('or',a)
    for c in range(83):put('one',[idx(f'x_{c}_{v}') for v in range(83)])
    for v in range(83):put('one',[idx(f'x_{c}_{v}') for c in range(83)])
    put('linear',[idx('x_0_0')],[1],[1,1]);support=[idx(f's_{r}') for r in range(83)]
    put('linear',support,[1]*83,[-9223372036854775808,37])
    for j in range(1,9):
        bits=[idx(f'b_{j}_{k}') for k in range(7)]
        put('linear',bits,[1<<k for k in range(7)],[-9223372036854775808,82])
        for k in range(7):
            prev=support if k==0 else [idx(f'z_{j}_{k-1}_{r}') for r in range(83)]
            for r in range(83):
                y=idx(f'z_{j}_{k}_{r}');a=prev[(r-(1<<k))%83];v=prev[r];b=bits[k]
                for lits in ([neg(b),neg(y),a],[neg(b),y,neg(a)],[b,neg(y),v],[b,y,neg(v)]):clause(lits)
    for j,row in enumerate(d['panels']):
        times=set((c,t%83) for t,c in enumerate(row[:2*len(row)//3]))
        for c,t in sorted(times):
            for v in range(83):clause([neg(idx(f'x_{c}_{v}')),idx(f's_{(v-t)%83}') if j==0 else idx(f'z_{j}_6_{(v-t)%83}')])
    actual=collections.Counter(json.dumps(c,separators=(',',':')) for c in z['constraints']);assert actual==expected
    assert z['objective']=={'vars':support,'coeffs':[1]*83,'offset':0.0,'scaling_factor':1.0}
    # Evaluate every exported clause on the independently interpreted supplied key.
    values=[];q=d['key']['q'];b=d['key']['beta'];S=set(d['key']['support'])
    for name,domain in variables:
        kind,*parts=name.split('_');v=list(map(int,parts))
        if kind=='x':x=int(q[v[0]]==v[1])
        elif kind=='s':x=int(v[0] in S)
        elif kind=='b':x=(b[v[0]]>>v[1])&1
        else:
            j,k,r=v;x=int((r-(b[j]%2**(k+1)))%83 in S)
        values.append(x)
    def lit(i):return values[i] if i>=0 else 1-values[-1-i]
    for c in z['constraints']:
        if c[0]=='or':assert any(lit(i) for i in c[1])
        elif c[0]=='one':assert sum(lit(i) for i in c[1])==1
        else:
            value=sum(values[i]*a for i,a in zip(c[1],c[2]));domain=c[3]
            assert any(domain[k]<=value<=domain[k+1] for k in range(0,len(domain),2))
    return len(expected),len(z['constraints'])
def main():
    pf=read(P/'preflight.json');assert pf['code_sha256']==sha(P/'run.py') and pf['protocol_sha256']==sha(P/'PROTOCOL.md')
    tiny_rng=random.Random(134900);tiny_assignments=0
    for i,record in enumerate(pf['preflight']['tiny']):
        if i<8:
            rng=random.Random(134900+i);q=list(range(5));rng.shuffle(q);S=sorted(rng.sample(range(5),2));bases=[rng.randrange(5) for _ in range(2)];data=[]
            for b in bases:
                row=[]
                for t in range(6):
                    options=[s for s in S if not row or q.index((s+b+t)%5)!=row[-1]]
                    row.append(q.index((rng.choice(options)+b+t)%5))
                data.append(row)
        else:data=[[tiny_rng.randrange(5) for _ in range(6)] for _ in range(2)]
        minimum=5
        for tail in itertools.permutations(range(1,5)):
            key=(0,)+tail
            for base in range(5):
                residues=set()
                for j,row in enumerate(data):
                    residues.update((key[c]-t-(base if j else 0))%5 for t,c in enumerate(row))
                minimum=min(minimum,len(residues));tiny_assignments+=1
        assert minimum==record['minimum'] and record['status']==('INFEASIBLE' if minimum>2 else 'OPTIMAL')
    assert len(pf['preflight']['tiny'])==16 and pf['preflight']['rotation_cases']==6914 and pf['preflight']['zero_limit']=='UNKNOWN'
    total=0
    corpus=read(ROOT/'data/corpus.json');lengths=[len(corpus['full'][n]) for n in corpus['names']]
    for i,k in enumerate([26,37,26,37]):
        d=read(P/f'plant{i}.json');rng=random.Random(134001+i);q=list(range(83));rng.shuffle(q);S=sorted(rng.sample(range(83),k));b=[rng.randrange(83) for _ in lengths];inv={v:c for c,v in enumerate(q)}
        g=q[0];h=b[0]
        assert d['key']=={'q':[(v-g)%83 for v in q],'beta':[(v-h)%83 for v in b],'support':sorted((v+h-g)%83 for v in S)}
        for j,n in enumerate(lengths):
            previous=None
            for t in range(n):
                options=[s for s in S if previous is None or inv[(s+b[j]+t)%83]!=previous]
                code=rng.choice(options);raw=inv[(code+b[j]+t)%83];assert raw==d['panels'][j][t] and (code+h-g)%83==d['codes'][j][t];previous=raw
        total+=source_check(d);e=read(P/f'conjugate{i}.json');rename=list(range(83));random.Random(134100+i).shuffle(rename)
        assert e['panels']==[[rename[c] for c in row] for row in d['panels']]
        total+=source_check(e)
    with gzip.open(P/'plant0_model.json.gz','rt',encoding='utf8') as f:z=json.load(f)
    assert z['builder_sha256']==sha(P/'run.py');d=read(P/'plant0.json');unique,count=model_check(z,d)
    damaged=0
    for field in ('constraints','objective','variables'):
        bad=copy.deepcopy(z)
        if field=='constraints':bad[field].pop()
        elif field=='objective':bad[field]['coeffs'][0]=2
        else:bad[field][0][1]=[1,1]
        try:model_check(bad,d)
        except AssertionError:damaged+=1
    assert damaged==3
    r=read(P/'run.json');assert r['code_sha256']==sha(P/'run.py')
    for a in r['results']:
        d=read(P/(a['label']+'.json'));assert a['input_sha256']==sha(P/(a['label']+'.json')) and a['code_sha256']==sha(P/'run.py') and a['exit_code']==0
        expected=next(x for x in pf['supplied_key_audits'] if x['label']==a['label']);assert a['model_sha256']==expected['model_sha256']
        assert 'num_workers: 1' in a['parameters'] and 'max_time_in_seconds: 180' in a['parameters'] and 'random_seed: 134' in a['parameters']
        if a['key'] is None:assert a['status']=='UNKNOWN' and a['suffix_correct'] is None and not a['recovery_pass']
        else:
            key=a['key'];good=0
            for j,row in enumerate(d['panels']):
                for t,c in enumerate(row):
                    code=(key['q'][c]-key['beta'][j]-t)%83
                    if t<2*len(row)//3:assert code in key['support']
                    else:good+=code==d['codes'][j][t]
            assert good==a['suffix_correct'] and a['recovery_pass']==(key==d['key'] and good==348)
    assert not r['results'][-1]['recovery_pass'] or len(r['results'])==8
    out={'status':'PASS_SOURCE_REPLAY_AND_FIRST_SERIALIZED_MODEL_AND_RESULTS','source_cells':total,'tiny_gauged_keys_checked':tiny_assignments,'first_model_constraints':count,'unique_constraints':unique,'damage_cases':damaged,'native_fits':len(r['results']),'code_sha256':sha(__file__),'run_sha256':sha(P/'run.json'),'model_file_sha256':sha(P/'plant0_model.json.gz'),'preflight_sha256':sha(P/'preflight.json')}
    (P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
