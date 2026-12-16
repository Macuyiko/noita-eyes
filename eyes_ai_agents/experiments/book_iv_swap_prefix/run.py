import csv,hashlib,io,itertools,json,random,sys,time
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT))
from experiments.book_passage_prefix.run import normalize
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()).hexdigest()
def lcp(a,b):
    i=0
    while i<min(len(a),len(b)) and a[i]==b[i]:i+=1
    return i
def signature(rows):return {a+'/'+b:lcp(rows[a],rows[b]) for a,b in itertools.combinations(rows,2)}
def transport(rows,u):return {name:[h if c==u else u if c==h else c for c in row[1:]] for name,row in rows.items() for h in [row[0]]}
def tree(rows):
    nodes=[]
    def visit(names):
        at=len(nodes);nodes.append(None)
        if len(names)==1:nodes[at]={'leaf':names[0]};return at
        depth=min(lcp(rows[a],rows[b]) for a,b in itertools.combinations(names,2));assert depth<min(len(rows[name]) for name in names);groups={}
        for name in names:groups.setdefault(rows[name][depth],[]).append(name)
        children=[visit(group) for group in sorted(groups.values(),key=lambda v:min(v))];nodes[at]={'depth':depth,'children':children};return at
    visit(list(rows));return nodes
def fit(pool,rows):
    nodes=tree(rows);lengths={name:len(row) for name,row in rows.items()};minimum=min(lengths.values());maxdepth=max([v['depth']+1 for v in nodes if 'depth' in v]+[0]);positions=[(key,start) for key,text in sorted(pool.items()) for start in range(max(0,len(text)-minimum+1))];indices={d:{} for d in range(maxdepth+1)}
    for d,idx in indices.items():
        for key,start in positions:
            if len(pool[key])-start>=d:idx.setdefault(pool[key][start:start+d],[]).append((key,start))
    memo={};calls=0;begin=time.monotonic()
    def solve(nodeid,prefix):
        nonlocal calls
        token=(nodeid,prefix)
        if token in memo:return memo[token]
        calls+=1
        if calls>2000000 or time.monotonic()-begin>60:raise TimeoutError
        node=nodes[nodeid];poss=indices[len(prefix)].get(prefix,[])
        if 'leaf' in node:
            name=node['leaf'];answer=next(({name:[key,start]} for key,start in poss if len(pool[key])-start>=lengths[name]),None);memo[token]=answer;return answer
        depth=node['depth'];fullprefixes=sorted({pool[key][start:start+depth] for key,start in poss if len(pool[key])-start>depth});answer=None
        for fullprefix in fullprefixes:
            poss2=indices[depth].get(fullprefix,[]);chars=sorted({pool[key][start+depth] for key,start in poss2 if len(pool[key])-start>depth});domains=[]
            for child in node['children']:
                domain={}
                for ch in chars:
                    witness=solve(child,fullprefix+ch)
                    if witness is not None:domain[ch]=witness
                domains.append(domain)
            def assign(i,used,out):
                if i==len(domains):return out
                for ch,witness in sorted(domains[i].items()):
                    if ch not in used:
                        found=assign(i+1,used|{ch},dict(out,**witness))
                        if found is not None:return found
                return None
            answer=assign(0,set(),{})
            if answer is not None:break
        memo[token]=answer;return answer
    try:
        witness=solve(0,'');return {'status':'PREFIX_RELAXATION_WITNESS' if witness is not None else 'NO_PREFIX_ASSIGNMENT','witness':witness,'memo_calls':calls,'eligible_starts':len(positions)}
    except TimeoutError:return {'status':'UNKNOWN_BUDGET','witness':None,'memo_calls':calls,'eligible_starts':len(positions)}
def physical(index,shape):
    rng=random.Random(349001+index);prefix={'E1':'abc'+'x'*21+'g','W1':'abc'+'x'*21+'h','E2':'abc'+'x'*21+'i','W2':'abdxxg','W3':'abdxxh','E3':'abdxxexxxg','E4':'abdxxexxxf'+'x'*10+'g','W4':'abdxxexxxf'+'x'*10+'h','E5':'abdxxexxxf'+'x'*10+'i'};plain={name:prefix[name]+''.join(rng.choice('abcdefghijklmnopqrstuvwxyz0123456789 .,!?') for _ in range(len(row)-1-len(prefix[name]))) for name,row in shape.items()};alphabet=sorted(set(''.join(plain.values())));heads=rng.sample(range(83),len(alphabet));perms={}
    for c,head in zip(alphabet,heads):
        rest=[v for v in range(83) if v!=head];rng.shuffle(rest);perms[c]=[head]+rest
    deck=rng.sample(range(83),83);u=deck[0];headers=[u]+rng.sample([v for v in range(83) if v!=u],8);raw={};common={}
    for (name,text),h in zip(plain.items(),headers):
        d=deck[:];j=d.index(h);d[0],d[j]=d[j],d[0];out=[h];reference=[];cdeck=deck[:]
        for c in text:d=[d[i] for i in perms[c]];out.append(d[0]);cdeck=[cdeck[i] for i in perms[c]];reference.append(cdeck[0])
        raw[name]=out;common[name]=reference
    assert transport(raw,u)==common and signature(common)==signature(plain);decision=fit(plain,common);assert decision['status']=='PREFIX_RELAXATION_WITNESS';negative=fit({'uniform':'a'*600},common);assert negative['status']=='NO_PREFIX_ASSIGNMENT'
    return {'seed':349001+index,'deck':deck,'permutations':perms,'headers':headers,'plaintext':plain,'raw':raw,'common':common,'decision':decision,'negative':negative,'key_sha256':digest([deck,perms]),'input_sha256':digest(raw)}
def main():
    shape=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,shape.values()))==1036;rng=random.Random(349000);tiny=[]
    for i in range(64):
        rows={name:''.join(rng.choice('ab') for _ in range(3)) for name in ['a','b','c']}
        if len(set(rows.values()))<3:rows={'a':'aaa','b':'aab','c':'aba'}
        pool={str(j):''.join(rng.choice('abc') for _ in range(5)) for j in range(2)};answer=fit(pool,rows);sig=signature(rows);poss=[(k,s) for k,t in pool.items() for s in range(len(t)-2)];oracle=any(signature({n:pool[k][s:s+3] for n,(k,s) in zip(rows,choice)})==sig for choice in itertools.product(poss,repeat=3));assert (answer['status']=='PREFIX_RELAXATION_WITNESS')==oracle;tiny.append({'rows':rows,'pool':pool,'answer':answer,'oracle':oracle})
    plants=[physical(i,shape) for i in range(8)];source=ROOT/'experiments/book_source/resources/common.csv';reader=csv.reader(io.StringIO(source.read_text(encoding='utf-8-sig'),newline=''));head=next(reader);col=head.index('en');fields={row[0]:row[col] for row in reader if row and ('book' in row[0].lower() or 'tablet' in row[0].lower())};assert len(fields)==63;prior=json.loads((ROOT/'experiments/book_passage_prefix/result.json').read_text());geometries={};heads=[]
    for u in range(83):
        rows=transport(shape,u);sig=signature(rows);key=digest(sig);geometries.setdefault(key,{'signature':sig,'rows':rows,'heads':[]})['heads'].append(u);heads.append(key)
    deps=[ROOT/'data/corpus.json',source,ROOT/'experiments/book_passage_prefix/run.py',ROOT/'experiments/book_passage_prefix/result.json',P/'PLAN.md',Path(__file__)]
    r={'hashes':{str(p.relative_to(ROOT)):sha(p) for p in deps},'tiny':tiny,'plants':plants,'head_geometry':heads,'geometries':geometries,'profiles':{}}
    def save():(P/'result.json').write_text(json.dumps(r,indent=2)+'\n')
    save()
    for mode in ['letters','space','printable']:
        pool={key:normalize(text,mode) for key,text in fields.items()};assert digest(pool)==prior['sources'][mode]['pool_sha256'];answers={key:fit(pool,v['rows']) for key,v in geometries.items()};r['profiles'][mode]={'pool_sha256':digest(pool),'answers':answers};save();survivors=[u for u,key in enumerate(heads) if answers[key]['status']=='PREFIX_RELAXATION_WITNESS'];unknown=[u for u,key in enumerate(heads) if answers[key]['status']=='UNKNOWN_BUDGET'];print(mode,'surviving heads',survivors,'unknown',unknown,flush=True)
    controls=[]
    for i in range(16):
        rename=list(range(83));random.Random(349100+i).shuffle(rename);data={name:[rename[v] for v in row] for name,row in shape.items()};observed=[None]*83
        for u in range(83):observed[rename[u]]=digest(signature(transport(data,rename[u])));assert observed[rename[u]]==heads[u]
        controls.append({'seed':349100+i,'rename':rename,'input_sha256':digest(data),'head_geometry':observed})
    r['controls']=controls;r['terminal']=True;save();print('unique geometries',len(geometries),flush=True)
if __name__=='__main__':main()
