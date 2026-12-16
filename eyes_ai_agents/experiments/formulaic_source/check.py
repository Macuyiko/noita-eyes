from pathlib import Path
import collections, hashlib, itertools, json, re

P=Path(__file__).resolve().parent; R=P.parent.parent
r=json.loads((P/'result.json').read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for name,digest in r['inputs'].items(): assert sha(R/name)==digest
rows=json.loads((R/'data/corpus.json').read_text())['full']
assert sum(map(len,rows.values()))==1036
lengths={name:len(row)-1 for name,row in rows.items()}
names=list(rows)
def signature(passages):
    return {a+'/'+b:next((i for i in range(min(len(passages[a]),len(passages[b])))
                         if passages[a][i]!=passages[b][i]),min(len(passages[a]),len(passages[b])))
            for a,b in itertools.combinations(names,2)}
target=signature({n:row[1:] for n,row in rows.items()})
assert target==r['target_signature']

def hall(text,positions,depth,leaves,forbid=()):
    domains={n:{text[p+depth] for p in positions
                if len(text)-p>=lengths[n] and text[p+depth] not in forbid} for n in leaves}
    return all(len(set().union(*(domains[n] for n in subset)))>=k
               for k in range(1,len(leaves)+1) for subset in itertools.combinations(leaves,k))

def check(text,record):
    limit=max(0,len(text)-min(lengths.values())+1)
    assert record['length']==len(text) and record['eligible_starts']==limit
    generated={}
    for depth,leaves,key in [(24,['E1','W1','E2'],'p24'),(20,['E4','W4','E5'],'q20')]:
        buckets=collections.defaultdict(list)
        for i in range(limit):buckets[text[i:i+depth]].append(i)
        good={prefix:positions for prefix,positions in buckets.items()
              if len(positions)>=3 and hall(text,positions,depth,leaves)}
        del buckets
        assert set(good)=={x['prefix'] for x in record[key]}
        assert len(good)==len(record[key])
        for item in record[key]:
            assert set(item['leaves'])==set(leaves)
            positions=item['leaves']
            assert all(0<=p<=len(text)-lengths[n] and text[p:p+depth]==item['prefix']
                       for n,p in positions.items())
            assert len({text[p+depth] for p in positions.values()})==len(leaves)
        generated[key]=good
    qcomplete=set()
    # Independently index only relevant 5- and 9-prefixes in one source pass.
    keys5={p[:5] for p in generated['q20']}; keys9={p[:9] for p in generated['q20']}
    index5=collections.defaultdict(list); index9=collections.defaultdict(list)
    for i in range(limit):
        if text[i:i+5] in keys5:index5[text[i:i+5]].append(i)
        if text[i:i+9] in keys9:index9[text[i:i+9]].append(i)
    for prefix in generated['q20']:
        e3=any(len(text)-p>=lengths['E3'] and text[p+9]!=prefix[9] for p in index9[prefix[:9]])
        if e3 and hall(text,index5[prefix[:5]],5,['W2','W3'],forbid=[prefix[5]]):qcomplete.add(prefix)
    assert qcomplete=={x['prefix'] for x in record['q_complete']}
    p_roots=collections.defaultdict(set)
    for p in generated['p24']:p_roots[p[:2]].add(p[2])
    exists=any(p_roots[q[:2]]-{q[2]} for q in qcomplete)
    assert exists==(record['witness'] is not None)
    if exists:
        positions=record['witness'];assert set(positions)==set(names)
        assert all(0<=p<=len(text)-lengths[n] for n,p in positions.items())
        assert signature({n:text[p:p+lengths[n]] for n,p in positions.items()})==target
    return {'p24':len(generated['p24']),'q20':len(generated['q20']),
            'q_complete':len(qcomplete),'compatible':exists}

old=json.loads((P.parent/'source_prefix_tree/result.json').read_text())['calibration']
assert signature(old['rows'])==signature(old['encoded'])==target
for name,text in [('positive',old['source']),('negative',old['damaged']),('uniform','a'*len(old['source']))]:
    check(text,r['calibration'][name])
summary={}
for name,source in [('bible',P/'bible.raw.txt'),('holmes',P.parent/'homophonic_language/resources/en.txt')]:
    raw=source.read_text(encoding='utf-8-sig').splitlines()
    starts=[i for i,line in enumerate(raw) if line.startswith('*** START OF ') and line.rstrip().endswith('***')]
    ends=[i for i,line in enumerate(raw) if line.startswith('*** END OF ') and line.rstrip().endswith('***')]
    assert len(starts)==len(ends)==1 and starts[0]<ends[0]
    text=' '.join(''.join(ch if 'a'<=ch<='z' else ' ' for ch in
                        '\n'.join(raw[starts[0]+1:ends[0]]).lower()).split())
    assert text==(P/(name+'.normalized.txt')).read_text()
    result=r['sources'][name]
    if result['status']=='COMPLETE': summary[name]=check(text,result['result'])
    else: assert result['status']=='UNKNOWN_TIMEOUT';summary[name]={'status':'UNKNOWN_TIMEOUT'}
    print(name,summary[name],flush=True)
receipt={'status':'PASS','summary':summary,'result_sha256':sha(P/'result.json'),
         'checker_sha256':sha(Path(__file__))}
(P/'check.json').write_text(json.dumps(receipt,indent=2)+'\n')
