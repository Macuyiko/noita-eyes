import csv,functools,hashlib,html,io,itertools,json,random,re,unicodedata
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()).hexdigest()
def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def sig(rows):return {a+'/'+b:lcp(rows[a],rows[b]) for a,b in itertools.combinations(rows,2)}
def norm(text,mode):
    s=html.unescape(unicodedata.normalize('NFC',text).lower())
    for a,b in [('\\n','\n'),('\\r','\r'),('\\t','\t')]:s=s.replace(a,b)
    s=re.sub('<[^>]*>','',s)
    if mode=='letters':return ''.join(c for c in s if c in 'abcdefghijklmnopqrstuvwxyz')
    if mode=='space':return ' '.join(re.sub('[^a-z]',' ',s).split())
    return ' '.join(s.split())
def undo(rows,u):
    out={}
    for name,row in rows.items():
        perm=list(range(83));perm[u],perm[row[0]]=perm[row[0]],perm[u];out[name]=[perm[x] for x in row[1:]]
    return out
def reference(pool,rows):
    lengths={name:len(row) for name,row in rows.items()};positions=[(key,start) for key,text in sorted(pool.items()) for start in range(max(0,len(text)-min(lengths.values())+1))];nodes=[]
    # Build target hierarchy from LCP equivalence classes, not next-symbol groups.
    def hierarchy(names):
        at=len(nodes);nodes.append(None)
        if len(names)==1:nodes[at]=(None,names[0]);return at
        depth=min(lcp(rows[a],rows[b]) for a,b in itertools.combinations(names,2));groups=[];pending=set(names)
        while pending:
            a=min(pending);group=sorted(b for b in pending if b==a or lcp(rows[a],rows[b])>depth);pending.difference_update(group);groups.append(group)
        assert len(groups)>1;nodes[at]=(depth,[hierarchy(group) for group in groups]);return at
    hierarchy(list(rows));memo={}
    @functools.lru_cache(None)
    def matching(prefix):
        if not prefix:return tuple(positions)
        return tuple((key,start) for key,start in matching(prefix[:-1]) if len(pool[key])-start>=len(prefix) and pool[key][start+len(prefix)-1]==prefix[-1])
    def solve(nodeid,prefix):
        token=(nodeid,prefix)
        if token in memo:return memo[token]
        depth,child=nodes[nodeid];poss=matching(prefix)
        if depth is None:answer=any(len(pool[key])-start>=lengths[child] for key,start in poss);memo[token]=answer;return answer
        fullprefixes=sorted({pool[key][start:start+depth] for key,start in poss if len(pool[key])-start>depth})
        for full in fullprefixes:
            chars={pool[key][start+depth] for key,start in poss if len(pool[key])-start>depth and pool[key].startswith(full,start)};domains=[{c for c in chars if solve(k,full+c)} for k in child];success=True
            for mask in range(1,1<<len(domains)):
                union=set().union(*(domains[i] for i in range(len(domains)) if mask>>i&1))
                if len(union)<mask.bit_count():success=False;break
            if success:memo[token]=True;return True
        memo[token]=False;return False
    return solve(0,'')
def witness_ok(answer,pool,rows):
    assert answer['status']!='UNKNOWN_BUDGET'
    if answer['status']=='NO_PREFIX_ASSIGNMENT':assert answer['witness'] is None;return False
    assert answer['status']=='PREFIX_RELAXATION_WITNESS' and set(answer['witness'])==set(rows);chosen={}
    for name,(key,start) in answer['witness'].items():assert key in pool and 0<=start<=len(pool[key])-len(rows[name]);chosen[name]=pool[key][start:start+len(rows[name])]
    assert all(lcp(chosen[a],chosen[b])==lcp(rows[a],rows[b]) for a,b in itertools.combinations(rows,2));return True
def main():
    r=json.loads((P/'result.json').read_text());assert r['terminal']
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h
    shape=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,shape.values()))==1036
    for f in r['tiny']:
        poss=[(key,start) for key,text in f['pool'].items() for start in range(len(text)-2)];oracle=any(sig({name:f['pool'][key][start:start+3] for name,(key,start) in zip(f['rows'],choice)})==sig(f['rows']) for choice in itertools.product(poss,repeat=3));assert oracle==f['oracle']==reference(f['pool'],f['rows']);assert witness_ok(f['answer'],f['pool'],f['rows'])==oracle
    physical_cells=0
    for index,plant in enumerate(r['plants']):
        assert plant['seed']==349001+index;rng=random.Random(plant['seed']);prefix={'E1':'abc'+'x'*21+'g','W1':'abc'+'x'*21+'h','E2':'abc'+'x'*21+'i','W2':'abdxxg','W3':'abdxxh','E3':'abdxxexxxg','E4':'abdxxexxxf'+'x'*10+'g','W4':'abdxxexxxf'+'x'*10+'h','E5':'abdxxexxxf'+'x'*10+'i'};plain={name:prefix[name]+''.join(rng.choice('abcdefghijklmnopqrstuvwxyz0123456789 .,!?') for _ in range(len(row)-1-len(prefix[name]))) for name,row in shape.items()};assert plain==plant['plaintext'];alphabet=sorted(set(''.join(plain.values())));heads=rng.sample(range(83),len(alphabet));perms={}
        for c,head in zip(alphabet,heads):rest=[v for v in range(83) if v!=head];rng.shuffle(rest);perms[c]=[head]+rest
        deck=rng.sample(range(83),83);u=deck[0];headers=[u]+rng.sample([v for v in range(83) if v!=u],8);assert deck==plant['deck'] and perms==plant['permutations'] and headers==plant['headers'];assert digest([deck,perms])==plant['key_sha256'] and digest(plant['raw'])==plant['input_sha256'];assert len({p[0] for p in perms.values()})==len(perms)
        inverse={c:[p.index(i) for i in range(83)] for c,p in perms.items()};observed={};common={}
        for (name,text),h in zip(plain.items(),headers):
            positions={card:i for i,card in enumerate(deck)};initial=positions.copy();positions[u],positions[h]=positions[h],positions[u];raw=[h];univ=[]
            for c in text:
                positions={v:inverse[c][p] for v,p in positions.items()};initial={v:inverse[c][p] for v,p in initial.items()};raw.append(next(v for v,p in positions.items() if p==0));univ.append(next(v for v,p in initial.items() if p==0));physical_cells+=2
            observed[name]=raw;common[name]=univ
        assert observed==plant['raw'] and common==plant['common'] and undo(observed,u)==common and sig(common)==sig(plain);assert witness_ok(plant['decision'],plain,common) and reference(plain,common);assert not witness_ok(plant['negative'],{'uniform':'a'*600},common) and not reference({'uniform':'a'*600},common)
    source=ROOT/'experiments/book_source/resources/common.csv';stream=io.StringIO(source.read_text(encoding='utf-8-sig'),newline='');header=next(csv.reader(stream));first='__record_key__';assert first not in header;reader=csv.DictReader(stream,fieldnames=[first]+header[1:]);fields={row[first]:row['en'] for row in reader if row[first] and ('book' in row[first].lower() or 'tablet' in row[first].lower())};assert len(fields)==63;prior=json.loads((ROOT/'experiments/book_passage_prefix/result.json').read_text());headgeometry=[]
    for u in range(83):
        rows=undo(shape,u);signature=sig(rows);key=digest(signature);headgeometry.append(key);assert key==r['head_geometry'][u] and signature==r['geometries'][key]['signature'] and r['geometries'][key]['rows']==undo(shape,r['geometries'][key]['heads'][0]) and u in r['geometries'][key]['heads']
    assert len(r['geometries'])==len(set(headgeometry))==32
    audited=0;survivors={}
    for mode,profile in r['profiles'].items():
        pool={key:norm(text,mode) for key,text in fields.items()};assert digest(pool)==profile['pool_sha256']==prior['sources'][mode]['pool_sha256'];assert set(profile['answers'])==set(r['geometries']);eligible=sum(max(0,len(text)-97) for text in pool.values())
        for key,answer in profile['answers'].items():
            rows=r['geometries'][key]['rows'];decision=reference(pool,rows);assert decision==witness_ok(answer,pool,rows);assert answer['eligible_starts']==eligible and 0<answer['memo_calls']<=2000000;audited+=1
        survivors[mode]=[u for u,key in enumerate(headgeometry) if profile['answers'][key]['status']=='PREFIX_RELAXATION_WITNESS']
    for i,control in enumerate(r['controls']):
        rename=list(range(83));random.Random(349100+i).shuffle(rename);assert rename==control['rename'];raw={name:[rename[v] for v in row] for name,row in shape.items()};assert digest(raw)==control['input_sha256']
        for u in range(83):assert digest(sig(undo(raw,rename[u])))==control['head_geometry'][rename[u]]==headgeometry[u]
    assert all(v==0 for v in sig(undo(shape,66)).values());assert all(v==1 for v in sig(undo(shape,5)).values())
    out={'status':'PASS','result_sha256':sha(P/'result.json'),'checker_sha256':sha(Path(__file__)),'surviving_heads':survivors,'unique_geometry_profile_decisions':audited,'full_enumerated_head_profile_cases':83*3,'tiny_oracles':64,'physical_body_trajectory_cells':physical_cells,'scope':'Independent LCP-equivalence hierarchy/source parsing/Hall matching/full witness geometry/inverse-position physical replay/seed-key regeneration/rename transport/hashes. Prefix relaxation only, no83permutation key or recovered plaintext.'};(P/'check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
