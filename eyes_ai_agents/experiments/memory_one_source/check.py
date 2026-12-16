import hashlib,itertools,json,re,unicodedata
from collections import defaultdict
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent;PN=['E1','W1','E2']
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
r=json.loads((P/'result.json').read_text(encoding='utf-8'))
for name,h in r['dependencies'].items():assert sha((R/name).read_bytes())==h
full=json.loads((R/'data/corpus.json').read_text())['full'];assert sum(map(len,full.values()))==1036

def pattern(seq):
    seen={};out=[]
    for value in seq:
        if value not in seen:seen[value]=len(seen)
        out.append(seen[value])
    return out

def row_groups(row):
    out=defaultdict(list)
    for i in range(1,len(row)):out[row[i-1]].append(i)
    return out

def local_ok(row,text):
    return all(pattern(row[i] for i in positions)==pattern(text[i-1] for i in positions) for positions in row_groups(row).values())

def cross_ok(a,ta,b,tb):
    # Independent cross-panel state partitions, not incremental table merging.
    for previous in set(a[:-1])&set(b[:-1]):
        positions_a=[i for i in range(1,len(a)) if a[i-1]==previous]
        positions_b=[i for i in range(1,len(b)) if b[i-1]==previous]
        outputs=[a[i] for i in positions_a]+[b[i] for i in positions_b]
        inputs=[ta[i-1] for i in positions_a]+[tb[i-1] for i in positions_b]
        if pattern(outputs)!=pattern(inputs):return False
    return True

def check(rows,pool,case):
    d=case['depth'];assert d==23
    for a,b in itertools.combinations(PN,2):
        assert rows[a][2:2+d]==rows[b][2:2+d] and rows[a][2+d]!=rows[b][2+d]
    minimum=min(len(rows[n])-1 for n in PN);expected=[]
    for field,text in sorted(pool.items()):
        buckets=defaultdict(list)
        for start in range(max(0,len(text)-minimum+1)):buckets[text[start+1:start+1+d]].append(start)
        for prefix,starts in sorted(buckets.items()):
            if len({text[s+1+d] for s in starts})<3:continue
            domains={n:[s for s in starts if len(text)-s>=len(rows[n])-1 and local_ok(rows[n],text[s:s+len(rows[n])-1])] for n in PN}
            expected.append(dict(field=field,prefix=prefix,starts=starts,domains=domains))
    assert expected==case['forks']
    # Independently build all three pair-compatibility graphs. Their triangles
    # characterize joint consistency, since the model's restrictions are pairwise.
    exists=False;triple_count=0
    for group in expected:
        text=pool[group['field']];edges={}
        for a,b in itertools.combinations(PN,2):
            edges[a,b]={(s,t) for s in group['domains'][a] for t in group['domains'][b] if cross_ok(rows[a],text[s:s+len(rows[a])-1],rows[b],text[t:t+len(rows[b])-1])}
        for a,b,c in itertools.product(*(group['domains'][n] for n in PN)):
            triple_count+=1
            if (a,b) in edges['E1','W1'] and (a,c) in edges['E1','E2'] and (b,c) in edges['W1','E2']:
                assert len({text[s+1+d] for s in [a,b,c]})==3;exists=True
    assert case['status']==('P_TRIPLE_COMPATIBLE' if exists else 'NO_P_TRIPLE')
    assert 0<=case['join_nodes']<=case['node_limit']==1_000_000
    if exists:
        w=case['witness'];text=pool[w['field']];starts=w['starts'];assert sha(canonical(w['partial_table']))==w['partial_table_sha256']
        table={(p,ch):c for p,ch,c in w['partial_table']};assert len(table)==len(w['partial_table'])
        for n in PN:
            start=starts[n];assert any(g['field']==w['field'] and start in g['domains'][n] for g in expected)
            for i in range(1,len(rows[n])):assert table[rows[n][i-1],text[start+i-1]]==rows[n][i]
    else:assert case['witness'] is None
    return dict(forks=len(expected),local_domains={n:sum(len(g['domains'][n]) for g in expected) for n in PN},joint_triples_examined=triple_count,compatible=exists)

# Independent tiny physical encoder oracle versus partition criterion.
tiny=0;keys=list(itertools.product(*(list(itertools.permutations([c for c in range(3) if c!=p])) for p in range(3))))
for row in itertools.product(range(3),repeat=5):
    if any(a==b for a,b in zip(row,row[1:])):continue
    for text in itertools.product(range(2),repeat=4):
        truth=any(all(key[row[i]][text[i]]==row[i+1] for i in range(4)) for key in keys)
        assert local_ok(row,text)==truth;tiny+=1
assert tiny==r['tiny_cases']==768

plants=[]
for plant in r['plants']:
    assert plant['size'] in [37,63] and len(plant['alphabet'])==plant['size']
    assert sha(canonical(plant['pool']))==plant['input_sha256'] and sha(canonical(plant['key']))==plant['key_sha256']
    key=plant['key'];assert len(key)==83
    for previous,row in enumerate(key):assert sorted(row)==[c for c in range(83) if c!=previous]
    assert {n:len(row) for n,row in plant['raw'].items()}=={n:len(row) for n,row in full.items()}
    for n,text in plant['texts'].items():
        row=plant['raw'][n];assert len(row)==len(text)+1
        assert all(key[row[i]][plant['alphabet'].index(ch)]==row[i+1] for i,ch in enumerate(text))
    positive=check(plant['raw'],plant['pool'],plant['result']);assert positive['compatible']
    check(plant['raw'],{'joined':plant['branch_lost_source']},plant['branch_lost'])
    check(plant['raw'],{'copy':plant['texts']['E1']*3},plant['duplicate'])
    source=plant['pool']['joined'];starts=plant['true_starts']
    assert all(source[starts[n]:starts[n]+len(plant['texts'][n])]==plant['texts'][n] for n in PN)
    assert all(cross_ok(plant['raw'][a],plant['texts'][a],plant['raw'][b],plant['texts'][b]) for a,b in itertools.combinations(PN,2))
    plants.append(positive)

raw=(R/'experiments/lumikki_rank_source/raw_collection.txt').read_text(encoding='utf-8-sig')
start=re.search(r'^\*\*\* START OF .*\*\*\*\s*$',raw,re.M);end=re.search(r'^\*\*\* END OF .*\*\*\*\s*$',raw,re.M);assert start and end
body=unicodedata.normalize('NFC',raw[start.end():end.start()]).lower();letters=set('abcdefghijklmnopqrstuvwxyzäöå');reports={}
for mode,case in r['cases'].items():
    normalized=''.join(ch for ch in body if ch in letters) if mode=='fi_letters' else ' '.join(''.join(ch if ch in letters else ' ' for ch in body).split())
    assert mode in ['fi_letters','fi_space']
    path=R/'experiments/lumikki_rank_source'/(mode+'.normalized.txt');assert normalized==path.read_text(encoding='utf-8')
    reports[mode]=check(full,{'collection':normalized},case)
perm=r['renaming'];assert sorted(perm)==list(range(83))
flat=[(name,i,row[i-1],row[i]) for name,row in full.items() for i in range(1,len(row))]
for previous in range(83):
    original=[(n,i,c) for n,i,p,c in flat if p==previous]
    renamed=[(n,i,perm[c]) for n,i,p,c in flat if perm[p]==perm[previous]]
    assert [(n,i) for n,i,c in original]==[(n,i) for n,i,c in renamed]
    assert pattern(c for n,i,c in original)==pattern(c for n,i,c in renamed)
receipt=dict(status='PASS',checker_sha256=sha(Path(__file__).read_bytes()),result_sha256=sha((P/'result.json').read_bytes()),dependencies=r['dependencies'],tiny_cases=tiny,plants=plants,sources=reports,scope='Source/profile/stationary locally-injective memory-one model P-group necessary test only; no general cipher/language exclusion or actual key')
(P/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items() if k!='dependencies'}))
