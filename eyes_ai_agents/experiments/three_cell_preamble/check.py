import csv,hashlib,html,io,itertools,json,re,unicodedata
from collections import defaultdict
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
r=json.loads((P/'result.json').read_text())
for name,h in r['dependencies'].items():assert sha((R/name).read_bytes())==h
full=json.loads((R/'data/corpus.json').read_text())['full'];assert sum(map(len,full.values()))==1036
assert all(row[1:3]==[66,5] for row in full.values())

def check(pool,record):
    depth=record['depth'];lengths=record['lengths'];groups=defaultdict(list)
    for key,text in pool.items():
        for start in range(max(0,len(text)-min(lengths.values())+1)):groups[text[start:start+depth]].append((key,start))
    accepted=[]
    for prefix,positions in groups.items():
        ds=[{pool[k][s+depth] for k,s in positions if len(pool[k])-s>=length} for length in lengths.values()]
        if all(len(set.union(*(ds[i] for i in subset)))>=len(subset) for size in range(1,4) for subset in itertools.combinations(range(3),size)):
            accepted.append(prefix)
    assert sorted(accepted)==[c['prefix'] for c in record['candidates']]
    assert record['eligible_starts']==sum(max(0,len(text)-min(lengths.values())+1) for text in pool.values())
    for candidate in record['candidates']:
        next_chars=[]
        for n,(key,start) in candidate['leaves'].items():
            assert len(pool[key])-start>=lengths[n] and pool[key][start:start+depth]==candidate['prefix']
            next_chars.append(pool[key][start+depth])
        assert len(set(next_chars))==3
    return dict(depth=depth,eligible_starts=record['eligible_starts'],forks=len(accepted),max_next_branches=max((len({pool[k][s+depth] for k,s in positions}) for positions in groups.values()),default=0))

source=R/'experiments/book_source/resources/common.csv';rows=csv.reader(io.StringIO(source.read_text(encoding='utf-8-sig'),newline=''));header=next(rows);assert header.count('en')==1;column=header.index('en');fields={}
for row in rows:
    if row and ('book' in row[0].lower() or 'tablet' in row[0].lower()):assert row[0] not in fields;fields[row[0]]=row[column]
assert len(fields)==63
reports={}
for mode,profile in r['profiles'].items():
    pool={}
    for key,value in fields.items():
        text=html.unescape(unicodedata.normalize('NFC',value).lower())
        text=text.replace('\\n','\n').replace('\\r','\r').replace('\\t','\t');text=re.sub('<[^>]*>','',text)
        if mode=='letters':text=re.sub('[^a-z]','',text)
        elif mode=='space':text=' '.join(re.sub('[^a-z]',' ',text).split())
        else:assert mode=='printable';text=' '.join(text.split())
        pool[key]=text
    assert sha(canonical(pool))==profile['pool_sha256']
    reports[mode]=[]
    for case in profile['cases']:
        h=case['header_cells'];assert h in [1,3];assert case['body_cells']==1036-9*h
        out={}
        for label,names in [('P',['E1','W1','E2']),('Q3',['E4','W4','E5'])]:
            record=case['forks'][label];assert record['lengths']=={n:len(full[n])-h for n in names}
            for a,b in itertools.combinations(names,2):
                depth=next(i for i,(x,y) in enumerate(zip(full[a][h:],full[b][h:])) if x!=y);assert record['depth']==depth
            out[label]=check(pool,record)
        reports[mode].append(dict(header_cells=h,forks=out))
for fixture in r['fixtures']:
    assert sha(canonical(fixture['pool']))==fixture['input_sha256']
    assert check(fixture['pool'],fixture['positive'])['forks']>0
    assert check(fixture['damaged'],fixture['negative'])['forks']==0
    assert check({str(i):fixture['pool']['C'] for i in range(3)},fixture['copies'])['forks']==0
receipt=dict(status='PASS',checker_sha256=sha(Path(__file__).read_bytes()),result_sha256=sha((P/'result.json').read_bytes()),dependencies=r['dependencies'],profiles=reports,interpretation='Local necessary forks only; no full encoder/key/meaning witness. Independent Hall subsets versus producer branch assignments.')
(P/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items() if k!='dependencies'}))
