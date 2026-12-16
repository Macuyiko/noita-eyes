"""Independent raw certificates and trie-based encoder; no producer imports."""
from collections import Counter
import hashlib,itertools,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
r=json.loads((HERE/'result.json').read_bytes())
rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
assert sum(map(len,rows.values()))==1036
for p,h in r['hashes'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h

def trie_code(text,k):
    if not text:return []
    nodes=[{} for _ in range(k)];state=text[0];out=[]
    for c in text[1:]:
        if c in nodes[state]:state=nodes[state][c]
        else:
            out.append(state);nodes[state][c]=len(nodes);nodes.append({});state=c
    out.append(state)
    return out

def unpack(code,k):
    if not code:return ()
    words=[(i,) for i in range(k)];last=words[code[0]];out=last
    for c in code[1:]:
        assert c<=len(words)
        now=last+last[:1] if c==len(words) else words[c]
        words.append(last+now[:1]);out+=now;last=now
    return out

cal=[]
for k,limit in [(2,14),(3,9)]:
    n=0
    for length in range(limit+1):
        for text in itertools.product(range(k),repeat=length):
            code=trie_code(text,k)
            assert unpack(code,k)==text
            assert all(v==1 for v in Counter(zip(code,code[1:])).values())
            n+=1
    cal.append(dict(alphabet=k,max_length=limit,texts=n))
assert cal==r['calibration']
summaries=[]
for case in r['cases']:
    start=case['start_raw'];total=0
    for panel in case['panels']:
        row=rows[panel['name']];counts=Counter(zip(row[start:],row[start+1:]))
        assert sum(v>1 for v in counts.values())==panel['distinct_repeated']
        assert sum(v-1 for v in counts.values() if v>1)==panel['extra_occurrences']
        for cert in panel['repeated_bigrams']:
            pos=[i for i in range(start,len(row)-1) if row[i:i+2]==cert['pair']]
            assert pos==cert['positions'] and len(pos)>1
        total+=panel['extra_occurrences']
    # First-appearance counting independently obtains all prefix union sizes.
    first={}
    for row in rows.values():
        for i,c in enumerate(row[start:]):first[c]=min(first.get(c,i),i)
    bounds=[]
    for p in case['prefixes']:
        t=p['last_relative_position'];size=sum(i<=t for i in first.values())
        assert p['distinct']==size and p['K_bound']==size-t
        bounds.append(size-t)
    assert max(bounds)==case['max_initial_alphabet_bound']
    summaries.append(dict(start_raw=start,repeated_bigrams=total,K_bound=max(bounds)))
sat=json.loads((HERE/'saturation.json').read_bytes())
for p,h in sat['hashes'].items():assert hashlib.sha256((HERE/p).read_bytes()).hexdigest()==h
for case in sat['cases']:
    c=case['strongest'];row=rows[c['name']]
    assert c['name']=='E5' and c['pair']==[5,49] and c['positions']==[2,36]
    assert row[2:4]==row[36:38]==[5,49]
    i=2-case['start_raw']
    assert c['first_relative']==i and c['K_bound']==83-i
out=dict(result_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
    saturation_sha256=hashlib.sha256((HERE/'saturation.json').read_bytes()).hexdigest(),
    checker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    summaries=summaries,calibration=cal,status='PASS')
(HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
