import hashlib,itertools,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()

def scan(rows,h):
    names=list(rows);matches=[];comparisons=0
    for a in names:
        for b in names:
            if a==b:continue
            for time in range(max(0,min(2*len(rows[a])//3-h,2*len(rows[b])//3-h-1))):
                comparisons+=1;i=h+time;j=i+1
                if rows[a][i]==rows[b][j]:matches.append(dict(early_panel=a,later_panel=b,early_raw=i,later_raw=j,value=rows[a][i],early_span=[i,i+1],later_span=[j,j+1]))
    return dict(raw_start=h,comparisons=comparisons,matches=matches,status='REFUTED_HARD_COMMON_PHASE_SHARED_UPDATE' if matches else 'UNKNOWN_NO_WITNESS')

def encode(headword,C,perm):
    deck=C[:];out=[]
    for h in headword:out.append(deck[h]);deck=[deck[p] for p in perm]
    return out

def fixture(shapes,seed,index):
    lengths=([83],[2,4,7,29,41],[3]+[4]*20)[index%3];perm=[];pool=[];mandatory=[];at=0
    rng=random.Random(seed)
    for size in lengths:
        perm+=list(range(at+1,at+size))+[at]
        allowed=list(range(at,at+size-(size%2),2));assert allowed
        mandatory.append(rng.choice(allowed));pool+=allowed;at+=size
    H=sorted(mandatory+rng.sample(sorted(set(pool)-set(mandatory)),37-len(mandatory)))
    assert not (set(H)&{perm[h] for h in H})
    C=list(range(83));rng.shuffle(C);words={n:[rng.choice(H) for _ in row] for n,row in shapes.items()};rows={n:encode(word,C,perm) for n,word in words.items()}
    for h in (0,1):assert not scan(rows,h)['matches']
    key=dict(C=C,P=perm,H=H)
    return dict(seed=seed,cycle_lengths=lengths,key=key,key_sha256=sha(canonical(key)),words=words,rows=rows)

def main():
    corpuspath=R/'data/corpus.json';corpus=json.loads(corpuspath.read_bytes());rows=corpus['full'];assert sum(map(len,rows.values()))==1036
    tiny=[]
    for n in range(2,7):
        cases=valid=0
        for perm in itertools.permutations(range(n)):
            for mask in range(1<<n):
                H=[x for x in range(n) if mask>>x&1]
                direct=all(a!=perm[b] for a in H for b in H)
                overlap=set(H)&{perm[x] for x in H};assert direct==(not overlap);cases+=1;valid+=direct
        tiny.append(dict(n=n,cases=cases,valid=valid))
    assert sum(v['cases'] for v in tiny)==50360
    fixtures=[fixture(rows,359001+i,i) for i in range(6)]
    # Valid observed no-doubles is weaker than an all-input-pairs guarantee.
    toyC=[0,1,2];toyP=[1,2,0];toyH=[0,1];toywords=dict(A=[0,0],B=[1,1]);toyrows={n:encode(word,toyC,toyP) for n,word in toywords.items()}
    assert all(a!=b for row in toyrows.values() for a,b in zip(row,row[1:]));assert toyrows['B'][0]==toyrows['A'][1]==1
    cases=[scan(rows,h) for h in (0,1)]
    pi=list(range(83));random.Random(359201).shuffle(pi);renamed={n:[pi[c] for c in row] for n,row in rows.items()};control=[scan(renamed,h) for h in (0,1)]
    for a,b in zip(cases,control):assert [{**w,'value':pi[w['value']]} for w in a['matches']]==b['matches']
    result=dict(corpus_sha256=sha(corpuspath.read_bytes()),source_receipt_sha256=sha((R/'experiments/community_xgak_definition/receipt.json').read_bytes()),tiny=tiny,fixtures=fixtures,cases=cases,
      global_invariance=dict(permutation=pi,cases=control),outside_hard_guarantee=dict(C=toyC,P=toyP,H=toyH,words=toywords,rows=toyrows),code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()))
    (P/'result.json').write_bytes(canonical(result)+b'\n')
    print(json.dumps(dict(tiny_cases=sum(v['cases'] for v in tiny),actual=[dict(h=c['raw_start'],matches=len(c['matches']),first=c['matches'][0] if c['matches'] else None,status=c['status']) for c in cases]),indent=2))

if __name__=='__main__':main()
