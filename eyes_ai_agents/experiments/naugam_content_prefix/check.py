"""Independent rotated-array and Hall-condition audit of every screen decision."""
import hashlib,itertools,json,math
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];N=83
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def origin(word,d,s):
    a=list(range(N));a=a[-s:]+a[:-s]if s else a;answer=[]
    for h in word:
        answer.append(a[h]);j=(h+d)%N;a[h],a[j]=a[j],a[h]
        a=a[-s:]+a[:-s]if s else a
    return answer
def physical(words,key,d,s,k):
    output=[]
    for word in words:
        # Independent stationary-frame positions, no moving arrays.
        loc={c:q for q,c in enumerate(key)};row=[]
        for raw,h in enumerate(word):
            assert 0<=h<(N if raw==0 else k)
            c=next(c for c,q in loc.items()if(q+raw*s)%N==h);row.append(c)
            other=next(card for card,q in loc.items()if q==(loc[c]+d)%N)
            loc[c],loc[other]=loc[other],loc[c]
        output.append(row)
    return output
def is_matchable(options):
    # Hall is needed only for failed matches. Full augmenting BFS provides
    # an independent accepted path, and every failed result has a Hall witness.
    owners={};assigned={}
    for start in range(len(options)):
        queue=[start];prev={start:None};via={};free=None
        for i in queue:
            for q in options[i]:
                if q not in owners:free=(i,q);break
                j=owners[q]
                if j not in prev:prev[j]=i;via[j]=q;queue.append(j)
            if free is not None:break
        if free is None:
            # The reached left vertices themselves form a deficient Hall set.
            union=set().union(*(set(options[i])for i in prev))
            assert len(union)<len(prev)
            return False
        i,q=free
        while True:
            owners[q]=i;assigned[i]=q
            if prev[i]is None:break
            q=via[i];i=prev[i]
    assert len(assigned)==len(options)and len(set(assigned.values()))==len(options)
    return True
def evaluate(rows,qs,cts,d):
    pairs=[(q,c)for Q,C in zip(qs,cts)for q,c in zip(Q,C)]
    forward={};back={}
    for q,c in pairs:
        if forward.get(q,c)!=c or back.get(c,q)!=q:return'binding',None
        forward[q]=c;back[c]=q
    options=[]
    for i,row in enumerate(rows):
        Q=set(qs[int(i>=3)]);H=row[0]
        allowed=[]
        for q in range(N):
            if q in forward and forward[q]!=H:continue
            if H in back and back[H]!=q:continue
            if q in Q or(q+d)%N in Q:continue
            allowed.append(q)
        options.append(allowed)
    return('accepted'if is_matchable(options)else'nonce'),(forward,options)
def fixtures():
    # Check the actual producer matching routine against brute force ALL
    # 4096 bipartite graphs on3left/4right vertices, including empty domains.
    from run import matching
    count=0
    for mask in range(1<<12):
        options=[[q for q in range(4)if mask>>(4*i+q)&1]for i in range(3)]
        brute=any(all(p[i]in options[i]for i in range(3))for p in itertools.permutations(range(4),3))
        result=matching(options)
        assert brute==(result is not None)==is_matchable(options)
        if result is not None:assert len(set(result))==3 and all(q in options[i]for i,q in enumerate(result))
        count+=1
    return count
def main():
    r=json.loads((HERE/'result.json').read_bytes());assert r['status']=='COMPLETE'
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h,name
    assert sha(HERE/'source.json')==r['source_sha256'];config=json.loads((HERE/'config.json').read_bytes())
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());actual=[raw['full'][n]for n in raw['names']];assert sum(map(len,actual))==1036
    src=json.loads((HERE/'source.json').read_bytes());n,d,s,k=src['parameter']
    assert physical(src['words'],src['key'],d,s,k)==src['rows']
    for name in ['key','words','rows']:assert digest(src[name])==src[name+'_sha256']
    assert len({c for row in src['rows']for c in row[1:]})==83 and len({h for word in src['words']for h in word[1:]})==37
    for members,extent in [(range(3),24),(range(3,9),5),([4,6,7,8],9),([6,7,8],20)]:
        prefix=src['rows'][next(iter(members))][1:extent+1]
        assert all(src['rows'][i][1:extent+1]==prefix and src['rows'][i][0]not in prefix for i in members)
    # Reconstruct all raw hypotheses and the exact-head-word equivalences.
    groups={};rawcount=0
    for a,b,(li,alphabet)in itertools.product(config['A3'],config['B6'],enumerate(config['alphabets'])):
        rawcount+=1;heads=tuple(tuple(alphabet.index(c)for c in text)for text in [a,b]);alias=dict(A3=a,B6=b,layout=li,K=len(alphabet))
        if heads not in groups:groups[heads]=dict(id=len(groups),A3_heads=list(heads[0]),B6_heads=list(heads[1]),aliases=[])
        groups[heads]['aliases'].append(alias)
    assert list(groups.values())==r['canonical_profiles']and rawcount==r['raw_cases']==64
    factor,offset=config['control_affine'];datasets=dict(source=src['rows'],actual=actual,renamed=[[(factor*c+offset)%N for c in row]for row in actual])
    accepted={tag:{(v['profile'],v['D'],v['S']):v for v in values}for tag,values in r['accepted'].items()}
    assert all(len(accepted[tag])==len(r['accepted'][tag])for tag in accepted)
    stats={tag:dict(candidates=0,ineligible=0,binding=0,nonce=0,accepted=0)for tag in datasets};decisions=hashlib.sha256();checks=0;lower=[]
    for p in r['canonical_profiles']:
        grouped={}
        for tag,rows in datasets.items():
            cs=[]
            for indexes,headword in [(range(3),p['A3_heads']),(range(3,9),p['B6_heads'])]:
                size=len(headword);C=rows[next(iter(indexes))][1:1+size]
                if any(rows[i][1:1+size]!=C or rows[i][0]in C for i in indexes):cs=None;break
                cs.append(C)
            grouped[tag]=cs
        for d,s in itertools.product(range(N),repeat=2):
            qs=[origin(p['A3_heads'],d,s),origin(p['B6_heads'],d,s)];statuses={}
            for tag,rows in datasets.items():
                stats[tag]['candidates']+=1;cts=grouped[tag]
                status,details=('ineligible',None)if cts is None else evaluate(rows,qs,cts,d)
                statuses[tag]=status;stats[tag][status]+=1
                token=(p['id'],d,s);w=accepted[tag].get(token)
                assert(status=='accepted')==(w is not None),(tag,token,status)
                if w is not None:
                    forward,options=details;key=w['key'];nonce=w['nonce_heads'];assert sorted(key)==list(range(N))
                    assert len(set(nonce))==9 and all(q in options[i]for i,q in enumerate(nonce))
                    assert w['bindings']==sorted([q,c]for q,c in forward.items())
                    assert all(key[q]==c for q,c in forward.items())and all(key[q]==row[0]for q,row in zip(nonce,rows))
                    # Replay every accepted witness and ALL exact alias alphabets.
                    word=[[h]+p['A3_heads'if i<3 else'B6_heads']for i,h in enumerate(nonce)]
                    kmin=min(a['K']for a in p['aliases']);out=physical(word,key,d,s,kmin)
                    assert all(row==real[:len(row)]for row,real in zip(out,rows));checks+=1
                    if tag=='actual':
                        fixed=set(forward)|set(nonce);free=N-len(fixed)
                        lower.append(dict(profile=p['id'],D=d,S=s,body_bindings=len(forward),fixed_with_chosen_nonce_positions=len(fixed),
                                          arbitrary_remaining_slots=free,root_completion_lower_bound_factorial_argument=free,
                                          root_completion_lower_bound_log2=math.lgamma(free+1)/math.log(2)))
                    if tag=='source'and token==(r['calibration_true_profile'],33,8):
                        assert all(src['key'][q]==c for q,c in forward.items())and all(q in options[i]for i,q in enumerate(src['nonce_heads']))
            assert statuses['actual']==statuses['renamed'];decisions.update(json.dumps([p['id'],d,s,statuses],sort_keys=True,separators=(',',':')).encode())
    assert stats==r['statistics']and decisions.hexdigest()==r['decision_sha256']
    graphcases=fixtures()
    a=dict(status='PASS',candidates_per_dataset=stats['actual']['candidates'],accepted_witnesses_replayed=checks,
           source_full1036_replay=True,matching_graph_controls=graphcases,conditional_root_ambiguity=lower,
           decision_sha256=decisions.hexdigest(),result_sha256=sha(HERE/'result.json'),checker_sha256=sha(HERE/'check.py'))
    assert not(HERE/'audit.json').exists();(HERE/'audit.json').write_text(json.dumps(a,indent=2)+'\n');print(json.dumps({k:v for k,v in a.items()if k!='conditional_root_ambiguity'},indent=2))
if __name__=='__main__':main()
