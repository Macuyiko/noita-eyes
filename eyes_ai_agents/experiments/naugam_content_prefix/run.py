import hashlib,itertools,json,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];N=83
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def origins(word,d,s):
    slots=list(range(N));answer=[]
    for t,h in enumerate(word,1):
        q=(h-t*s)%N;j=(q+d)%N;answer.append(slots[q]);slots[q],slots[j]=slots[j],slots[q]
    return answer
def matching(options):
    owner={}
    def visit(i,seen):
        for q in options[i]:
            if q in seen:continue
            seen.add(q)
            if q not in owner or visit(owner[q],seen):owner[q]=i;return True
        return False
    if not all(visit(i,set())for i in range(len(options))):return None
    answer=[None]*len(options)
    for q,i in owner.items():answer[i]=q
    return answer
def profiles(config):
    unique={};rawcount=0
    for a,b,(li,alphabet)in itertools.product(config['A3'],config['B6'],enumerate(config['alphabets'])):
        rawcount+=1;ha=[alphabet.index(c)for c in a];hb=[alphabet.index(c)for c in b];key=(tuple(ha),tuple(hb))
        alias=dict(A3=a,B6=b,layout=li,K=len(alphabet))
        if key not in unique:unique[key]=dict(id=len(unique),A3_heads=ha,B6_heads=hb,aliases=[])
        unique[key]['aliases'].append(alias)
    return rawcount,list(unique.values())
def group_data(rows,p):
    result=[]
    for members,heads in [(range(3),p['A3_heads']),(range(3,9),p['B6_heads'])]:
        length=len(heads);ct=rows[next(iter(members))][1:1+length]
        if any(row[1:1+length]!=ct for i,row in enumerate(rows)if i in members):return None
        if any(rows[i][0]in ct for i in members):return None
        result.append(ct)
    return result
def bind(qs,cts):
    bypos={};bylabel={}
    for groupq,groupct in zip(qs,cts):
        for q,c in zip(groupq,groupct):
            if q in bypos and bypos[q]!=c:return None
            if c in bylabel and bylabel[c]!=q:return None
            bypos[q]=c;bylabel[c]=q
    return bypos,bylabel
def fit(rows,qs,cts,d):
    bindings=bind(qs,cts)
    if bindings is None:return 'binding',None
    bypos,bylabel=bindings;options=[]
    for i,row in enumerate(rows):
        protected=set(qs[0 if i<3 else 1]);H=row[0]
        choices=[bylabel[H]]if H in bylabel else[q for q in range(N)if q not in bypos]
        options.append([q for q in choices if q not in protected and(q+d)%N not in protected])
    nonce=matching(options)
    if nonce is None:return 'nonce',None
    key=[None]*N
    for q,c in bypos.items():key[q]=c
    for row,q in zip(rows,nonce):assert key[q]in (None,row[0]);key[q]=row[0]
    remaining=sorted(set(range(N))-{c for c in key if c is not None})
    for q,c in zip([q for q,c in enumerate(key)if c is None],remaining):key[q]=c
    return 'accepted',dict(bindings=sorted([q,c]for q,c in bypos.items()),nonce_heads=nonce,key=key,unbound_root_slots=N-len(bypos))
def encrypt(words,key,d,s):
    rows=[]
    for word in words:
        a=key[:];row=[]
        for h in word:
            row.append(a[h]);j=(h+d)%N;a[h],a[j]=a[j],a[h];a=a[-s:]+a[:-s]if s else a
        rows.append(row)
    return rows
def plant(raw,config):
    rng=random.Random(config['seed']);n,d,s,k=config['source_parameter'];alphabet=config['alphabets'][0]
    assert len(alphabet)==k
    body=[[rng.randrange(k)for _ in range(len(raw['full'][name])-1)]for name in raw['names']]
    a=[alphabet.index(c)for c in config['A3'][0]]
    a+= [rng.randrange(k)for _ in range(24-len(a))]
    b=[alphabet.index(c)for c in 'there']
    b4=b+[rng.randrange(k)for _ in range(4)];b3=b4+[rng.randrange(k)for _ in range(11)]
    for i in range(3):body[i][:24]=a
    for i in range(3,9):body[i][:5]=b
    for i in [4,6,7,8]:body[i][:9]=b4
    for i in [6,7,8]:body[i][:20]=b3
    extents=[24,24,24,5,9,5,20,20,20]
    protected=[set(origins(word[:extent],d,s))for word,extent in zip(body,extents)]
    options=[[q for q in range(N)if q not in Q and(q+d)%N not in Q]for Q in protected]
    nonce=matching(options);assert nonce is not None
    key=list(range(N));rng.shuffle(key);words=[[h]+word for h,word in zip(nonce,body)];rows=encrypt(words,key,d,s)
    for members,extent in [(range(3),24),(range(3,9),5),([4,6,7,8],9),([6,7,8],20)]:
        prefix=rows[next(iter(members))][1:1+extent]
        assert all(rows[i][1:1+extent]==prefix and rows[i][0]not in prefix for i in members)
    assert sum(map(len,rows))==1036 and len(set(row[0]for row in rows))==9
    assert all(a!=b for row in rows for a,b in zip(row[1:],row[2:]))
    return dict(seed=config['seed'],parameter=[N,d,s,k],key=key,words=words,rows=rows,nonce_heads=nonce,protected_extents=extents,
                key_sha256=digest(key),words_sha256=digest(words),rows_sha256=digest(rows),all_body_labels=len({c for row in rows for c in row[1:]}),all_body_heads=len({h for w in words for h in w[1:]}))
def main():
    assert not(HERE/'result.json').exists();start=time.perf_counter();raw=json.loads((ROOT/'data/corpus.json').read_bytes());assert sum(map(len,raw['full'].values()))==1036
    config=json.loads((HERE/'config.json').read_bytes());rawcount,ps=profiles(config);source=plant(raw,config)
    (HERE/'source.json').write_text(json.dumps(source,indent=2)+'\n')
    actual=[raw['full'][n]for n in raw['names']];mult,offset=config['control_affine']
    datasets=dict(source=source['rows'],actual=actual,renamed=[[((c*mult+offset)%N)for c in row]for row in actual])
    assert all(len(set(row[0]for row in rows))==9 for rows in datasets.values())
    stats={tag:dict(candidates=0,ineligible=0,binding=0,nonce=0,accepted=0)for tag in datasets};accepted={tag:[]for tag in datasets};decision=hashlib.sha256();gates={}
    done=True
    for p in ps:
      grouped={tag:group_data(rows,p)for tag,rows in datasets.items()}
      for d,s in itertools.product(range(N),repeat=2):
        if time.perf_counter()-start>config['wall_seconds']:done=False;break
        qs=[origins(p['A3_heads'],d,s),origins(p['B6_heads'],d,s)];statuses={}
        for tag,rows in datasets.items():
            stats[tag]['candidates']+=1;ct=grouped[tag]
            status,witness=('ineligible',None)if ct is None else fit(rows,qs,ct,d)
            stats[tag][status]+=1;statuses[tag]=status
            if witness:
                words=[[h]+p['A3_heads'if i<3 else'B6_heads']for i,h in enumerate(witness['nonce_heads'])]
                out=encrypt(words,witness['key'],d,s)
                assert all(row==real[:len(row)]for row,real in zip(out,rows))
                accepted[tag].append(dict(profile=p['id'],D=d,S=s,**witness))
        assert statuses['actual']==statuses['renamed']
        decision.update(json.dumps([p['id'],d,s,statuses],sort_keys=True,separators=(',',':')).encode())
      if not done:break
    trueprofile=next(p['id']for p in ps if any(a['A3']=='this is the 'and a['B6']=='there'and a['layout']==0 for a in p['aliases']))
    calibration=any(v['profile']==trueprofile and v['D']==33 and v['S']==8 for v in accepted['source'])
    assert calibration
    result=dict(status='COMPLETE'if done else'PARTIAL_UNKNOWN',raw_cases=rawcount,canonical_profiles=ps,statistics=stats,accepted=accepted,
                calibration_true_profile=trueprofile,calibration_true_offsets_present=calibration,decision_sha256=decision.hexdigest(),
                source_sha256=sha(HERE/'source.json'),seconds=time.perf_counter()-start,
                hashes={str(p.relative_to(ROOT)):sha(p)for p in [ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'config.json',HERE/'run.py']},
                coordinates='zero-based/header-inclusive/half-open',all_actual_exposed=True,full_key_recovered=False,plaintext_established=False)
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items()if k not in ['accepted','canonical_profiles','hashes']},indent=2))
if __name__=='__main__':main()
