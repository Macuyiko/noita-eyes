import hashlib,itertools,json,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def packed(x):return json.dumps(x,separators=(',',':')).encode()+b'\n'
def digest(x):return hashlib.sha256(packed(x)).hexdigest()
def step(deck,h,d,s):
    a=deck[:];j=(h+d)%len(a);a[h],a[j]=a[j],a[h]
    return a[-s:]+a[:-s]if s else a

def finite(n,d,s,k,first,key,start):
    states=[step(key,h,d,s)for h in first];headers={key[h]for h in first};partners={key[(h+d)%n]for h in first};origin={c:i for i,c in enumerate(key)}
    counts=[0]*4;repeats=0;resync=0;diverged=0;dig=hashlib.sha256()
    def visit(states,prefix,words):
        nonlocal repeats,resync,diverged
        common=(set(states[0][:k])&set(states[1][:k]))-headers
        for code in sorted(common,key=origin.__getitem__):
            heads=[a.index(code)for a in states];shared=prefix+[code];word=[w+[h]for w,h in zip(words,heads)];t=len(shared)
            observed=next((u for u in range(t)if word[0][u]!=word[1][u]),None)
            predicted=next((u for u,c in enumerate(shared)if c in partners),None)
            assert observed==predicted,(n,d,s,k,first,shared,word)
            repeats+=code in prefix;diverged+=observed is not None
            resync+=observed is not None and observed<t-1 and heads[0]==heads[1]
            counts[t-1]+=1;dig.update(packed([[origin[c]for c in shared],word,observed]))
            if t<4:visit([step(a,h,d,s)for a,h in zip(states,heads)],shared,word)
    visit(states,[],[[],[]]);assert time.perf_counter()-start<90
    return dict(depth_counts=counts,repeated_label_cases=repeats,diverged_prefix_cases=diverged,resynced_head_cases=resync,trace_sha256=dig.hexdigest())

def main():
    start=time.perf_counter();assert not(HERE/'proof.json').exists();corpus=ROOT/'data/corpus.json'
    assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads(corpus.read_bytes());assert sum(len(raw['full'][n])for n in raw['names'])==1036
    cases=[];roots={}
    for n in [5,7,9]:
        k=n//2;keys=[list(range(n)),list(reversed(range(n)))];roots[str(n)]=keys;before=len(cases)
        for d,s in itertools.product(range(n),repeat=2):
            for first in itertools.combinations(range(n),2):
                a=finite(n,d,s,k,first,keys[0],start);b=finite(n,d,s,k,first,keys[1],start);assert a==b
                cases.append(dict(n=n,d=d,s=s,k=k,first=list(first),**a))
        print('PROOF',n,'configs',len(cases)-before,flush=True)
    oldpath=ROOT/'experiments/naugam_nonce_prefix_core/result.json';old=json.loads(oldpath.read_bytes());sharp=old['sharp83'][1]
    normal=sharp['words'][0];early=sharp['words'][8];late=sharp['words'][7];key=sharp['key'];d=36
    assert normal[1:]==[36,36]and early[1:]==[0,36]and late[1:]==[36,0]
    assert key[(early[0]+d)%83]==66 and key[(late[0]+d)%83]==5
    controls=[]
    for tag in ['nonce_label_in_body_prefix','different_roots']:
        c=next(c for c in old['negative_controls']if c['tag']==tag);indices=[0,2]if tag=='nonce_label_in_body_prefix'else[0,1]
        words=[c['words'][i]for i in indices];keys=[c['keys'][i]for i in indices];rows=[c['rows'][i]for i in indices];n,D,S,K=c['parameter'];P={keys[i][(words[i][0]+D)%n]for i in range(2)}
        assert rows[0][1]==rows[1][1]and rows[0][1]not in P and words[0][1]!=words[1][1]
        controls.append(dict(tag=tag,parameter=c['parameter'],keys=keys,words=words,rows=rows))
    result=dict(status='PASS',cases=cases,source_roots=roots,source_key_hashes={n:[digest(k)for k in keys]for n,keys in roots.items()},
        prefix_cases=sum(sum(r['depth_counts'])for r in cases),repeated_label_cases=sum(r['repeated_label_cases']for r in cases),
        resynced_head_cases=sum(r['resynced_head_cases']for r in cases),sharp83=sharp,premise_controls=controls,seconds=time.perf_counter()-start,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in[HERE/'PLAN.md',HERE/'theory.py',corpus,oldpath]})
    assert len(cases)==4195 and result['resynced_head_cases']>0 and result['seconds']<90
    (HERE/'proof.json').write_text(json.dumps(result,indent=2)+'\n');print('PROOF PASS',result['prefix_cases'],result['resynced_head_cases'],result['seconds'],flush=True)
if __name__=='__main__':main()
