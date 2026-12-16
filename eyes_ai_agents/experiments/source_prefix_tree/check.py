import collections,hashlib,itertools,json,re,unicodedata
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((P/'result.json').read_text(encoding='utf-8'))
deps=[R/'data/corpus.json',P/'run.py',P/'PLAN.md',P.parent/'lumikki_rank_source/raw_collection.txt']
for key,p in zip(['corpus_sha256','code_sha256','plan_sha256','raw_source_sha256'],deps):assert r[key]==sha(p)
c=json.loads(deps[0].read_text())['full'];assert sum(map(len,c.values()))==1036
lengths={n:len(a)-1 for n,a in c.items()};names=list(c)
def signature(rows):
    out={}
    for a,b in itertools.combinations(names,2):
        mismatch=next((i for i in range(min(len(rows[a]),len(rows[b]))) if rows[a][i]!=rows[b][i]),min(len(rows[a]),len(rows[b])))
        out[a+'/'+b]=mismatch
    return out
target=signature({n:a[1:] for n,a in c.items()});assert target==r['target_signature']
def hall(text,positions,depth,leaves,forbid=()):
    neighbours={n:{text[p+depth] for p in positions if len(text)-p>=lengths[n] and text[p+depth] not in forbid} for n in leaves}
    return all(len(set().union(*(neighbours[n] for n in subset)))>=k for k in range(1,len(leaves)+1) for subset in itertools.combinations(leaves,k))
def witnesses(text,prefix,leaves):
    assert set(leaves)<=set(names)
    extensions=[]
    for n,pos in leaves.items():
        assert 0<=pos<=len(text)-lengths[n] and text[pos:pos+len(prefix)]==prefix
        extensions.append(text[pos+len(prefix)])
    assert len(extensions)==len(set(extensions))
def occurrences(text,prefix):
    # Regex lookahead includes overlaps, unlike non-overlapping finditer.
    return [m.start() for m in re.finditer('(?='+re.escape(prefix)+')',text)]
def check_search(text,record):
    limit=max(0,len(text)-min(lengths.values())+1)
    assert record['length']==len(text) and record['eligible_starts']==limit
    generated={}
    for depth,leaves,key in [(24,['E1','W1','E2'],'p24'),(20,['E4','W4','E5'],'q20')]:
        buckets=collections.defaultdict(list)
        for i in range(limit):buckets[text[i:i+depth]].append(i)
        good={prefix:positions for prefix,positions in buckets.items() if len(positions)>=3 and hall(text,positions,depth,leaves)}
        del buckets
        assert set(good)=={x['prefix'] for x in record[key]} and len(good)==len(record[key])
        for item in record[key]:
            assert set(item['leaves'])==set(leaves);witnesses(text,item['prefix'],item['leaves'])
        generated[key]=good
    complete=set()
    for prefix in generated['q20']:
        e3=[p for p in occurrences(text,prefix[:9]) if len(text)-p>=lengths['E3'] and text[p+9]!=prefix[9]]
        positions=[p for p in occurrences(text,prefix[:5]) if len(text)-p>=min(lengths.values())]
        if e3 and hall(text,positions,5,['W2','W3'],forbid=[prefix[5]]):complete.add(prefix)
    assert complete=={x['prefix'] for x in record['q_complete']} and len(complete)==len(record['q_complete'])
    for item in record['q_complete']:
        assert set(item['leaves'])==set(['E3','E4','W4','E5','W2','W3'])
        leaves=item['leaves'];prefix=item['prefix']
        witnesses(text,prefix,{n:leaves[n] for n in ['E4','W4','E5']})
        assert text[leaves['E3']:leaves['E3']+9]==prefix[:9] and text[leaves['E3']+9]!=prefix[9]
        assert all(0<=leaves[n]<=len(text)-lengths[n] for n in leaves)
        assert all(text[leaves[n]:leaves[n]+5]==prefix[:5] for n in ['W2','W3'])
        assert len({prefix[5],text[leaves['W2']+5],text[leaves['W3']+5]})==3
    exists=any(p[:2]==q[:2] and p[2]!=q[2] for p in generated['p24'] for q in complete)
    assert exists==(record['witness'] is not None)
    if exists:
        selected=record['witness'];assert set(selected)==set(names)
        assert all(0<=pos<=len(text)-lengths[n] for n,pos in selected.items())
        passages={n:text[p:p+lengths[n]] for n,p in selected.items()}
        assert signature(passages)==target
    return dict(p24=len(generated['p24']),q20=len(generated['q20']),q_complete=len(complete),compatible=exists)
cal=r['calibration'];assert signature(cal['rows'])==target==signature(cal['encoded'])
assert all(cal['encoded'][n]==[(ord(ch)-97+i)%83 for i,ch in enumerate(cal['rows'][n])] for n in names)
assert cal['source']=='zz'.join(cal['rows'].values())
assert cal['damaged']=='zz'.join(('z'+row[1:]) if n in ['E1','W1','E2'] else row for n,row in cal['rows'].items())
check_search(cal['source'],cal['positive']);check_search(cal['damaged'],cal['negative']);check_search('a'*len(cal['source']),cal['uniform'])
raw=deps[3].read_text(encoding='utf-8-sig')
start=re.search(r'^\*\*\* START OF .*\*\*\*\s*$',raw,re.M);end=re.search(r'^\*\*\* END OF .*\*\*\*\s*$',raw,re.M)
assert start and end and start.end()<end.start()
body=unicodedata.normalize('NFC',raw[start.end():end.start()]).lower();alphabet=set('abcdefghijklmnopqrstuvwxyzäöå')
texts={'fi_letters':''.join(ch for ch in body if ch in alphabet),'fi_space':' '.join(''.join(ch if ch in alphabet else ' ' for ch in body).split())}
summary={}
for mode,text in texts.items():
    path=R/r['normalized'][mode]['path'];assert sha(path)==r['normalized'][mode]['sha256'] and path.read_text(encoding='utf-8')==text;deps.append(path)
    summary[mode]=check_search(text,r['sources'][mode])
receipt=dict(status='PASS',checker_sha256=sha(Path(__file__)),result_sha256=sha(P/'result.json'),dependencies={str(p.relative_to(R)):sha(p) for p in deps},summary=summary)
(P/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
