import hashlib
import itertools
import json
import math
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def even(p):return sum(p[i]>p[j]for i in range(len(p))for j in range(i+1,len(p)))%2==0

def closure(r,selected):
    # Opposite orientation, right composition: same generated finite group.
    n=r+1;identity=tuple(range(n));group={identity};todo=[identity]
    generators=[tuple(i if x==0 else j if x==i else 0 if x==j else x for x in range(n))for i,j in selected]
    while todo:
        p=todo.pop()
        for g in generators:
            q=tuple(p[g[x]]for x in range(n))
            if q not in group:group.add(q);todo.append(q)
    return group

def finish(partial):
    missing=[c for c in range(14)if c not in partial.values()];deck=[None]*14
    for x,c in partial.items():deck[x]=c
    free=[x for x in range(14)if x not in partial]
    for x,c in zip(free,missing):deck[x]=c
    if not even(deck):deck[free[-1]],deck[free[-2]]=deck[free[-2]],deck[free[-1]]
    return deck

def step(pos,pair,reverse=False):
    i,j=pair
    if reverse:return {c:i if x==0 else j if x==i else 0 if x==j else x for c,x in pos.items()}
    return {c:j if x==0 else 0 if x==i else i if x==j else x for c,x in pos.items()}

def encode(word,selectors,chart,entry=None,mask=0):
    entry=list(range(14))if entry is None else entry;pos={c:i for i,c in enumerate(entry)};ct=[]
    for symbol in word:
        i,j=selectors[symbol];edge=tuple(sorted(c for c,x in pos.items()if x in [i,j]));ct.append(chart[edge]);pos=step(pos,(i,j),bool(mask>>symbol&1))
    deck=[next(c for c,x in pos.items()if x==i)for i in range(14)]
    return ct,deck

def main():
    r=json.loads((HERE/'result.json').read_bytes())
    for path,h in r['hashes'].items():assert sha(ROOT/path)==h
    data=json.loads((ROOT/'data/corpus.json').read_bytes());rows=[data['full'][n]for n in data['names']]
    assert sum(map(len,rows))==1036 and len({v for row in rows for v in row})==83
    assert not r['premise']['complete_output_alphabet_established']and not r['premise']['common_reset_established']
    for case in r['algebra']['groups']:
        v=case['nonpivot'];edges=list(itertools.combinations(range(1,v+1),2));selected=[e for i,e in enumerate(edges)if case['mask']>>i&1]
        assert set().union(*(set(e)for e in selected))==set(range(1,v+1))
        g=closure(v,selected);assert len(g)==case['size']==math.factorial(v+1)//2
        assert hashlib.sha256(b''.join(bytes(p)for p in sorted(g))).hexdigest()==case['hash']
    for info in r['algebra']['classification']:
        v=info['nonpivot'];edges=[(1<<a)|(1<<b)for a,b in itertools.combinations(range(v),2)];full=0;stars=0
        for mask in range(1<<len(edges)):
            es=[e for i,e in enumerate(edges)if mask>>i&1];union=0
            for e in es:union|=e
            adjacent=any(a&b for a,b in itertools.combinations(es,2));disjoint=any(not(a&b)for a,b in itertools.combinations(es,2))
            if not adjacent:assert len(es)<=v//2
            if v>=4 and not disjoint:
                common=(1<<v)-1
                for e in es:common&=e
                assert len(es)<=v-1 and (common or union.bit_count()<=3)
            if union==(1<<v)-1:
                full+=1
                if v>=5 and v%2:
                    assert adjacent
                    if not disjoint:
                        assert len(es)==v-1 and any(all(e&(1<<c)for e in es)for c in range(v));stars+=1
        assert info==dict(nonpivot=v,graphs=1<<len(edges),full_support=full,odd_full_intersecting_stars=stars)
    embeddings=[];edges=list(itertools.combinations(range(14),2))
    for a,b in itertools.combinations(edges,2):
        shared=set(a)&set(b)
        if shared:
            c=next(iter(shared));u=next(x for x in a if x!=c);v=next(x for x in b if x!=c)
            deck=finish({1:c,2:u,3:v});left,right=(1,2),(1,3)
        else:deck=finish({1:a[0],4:a[1],2:b[0],3:b[1]});left,right=(1,4),(2,3)
        assert even(deck)and tuple(sorted(deck[x]for x in left))==a and tuple(sorted(deck[x]for x in right))==b
        embeddings.append([list(a),list(b),deck])
    assert r['embeddings']==dict(count=4095,incident=1092,hash=digest(embeddings))
    a=r['ambiguity'];charts={name:{tuple(e):c for e,c in pairs}for name,pairs in a['charts'].items()}
    proper={e:i%83 for i,e in enumerate(edges)};incident=proper.copy();incident[edges[1]]=0
    assert charts=={'proper':proper,'incident':incident}and all(len(set(ch.values()))==83 for ch in charts.values())
    stars=[(1,j)for j in range(2,14)];extra=[e for e in itertools.combinations(range(1,14),2)if 1 not in e]
    selectors={int(k):[tuple(e)for e in es]for k,es in a['selectors'].items()};assert selectors=={13:stars+extra[:1],37:stars+extra[:25]}
    for witness in a['witnesses']:
        ops=selectors[witness['input_alphabet']];chart=charts[witness['chart']]
        history=witness['history'];assert len(history)==64 and all(0<=x<12 for x in history)
        _,entry=encode(history,ops,chart);assert entry==witness['entry']
        left,right=witness['final_inputs'];assert left!=right
        c1,_=encode(history+[left],ops,chart);c2,_=encode(history+[right],ops,chart)
        assert c1==c2==witness['ciphertext']and digest(c1)==witness['ciphertext_hash']and c1[-1]==witness['same_final_output']
    # Positive12symbol result follows for every state from matching fibres.
    for color in set(proper.values()):
        es=[e for e,c in proper.items()if c==color]
        assert len(set().union(*(set(e)for e in es)))==2*len(es)
    cases=[]
    for mask in range(1,4096):
        k=(mask&-mask).bit_length()-1;t=r['orientations']['templates'][k]
        assert t['reverse_input']==k and t['next_input']!=(k) and even(t['entry'])
        ct,_=encode([k,t['next_input']],stars,proper,t['entry'],mask);assert ct==[0,0]
        cases.append([mask,k,ct])
    assert len(cases)==r['orientations']['masks']==4095 and digest(cases)==r['orientations']['case_hash']
    # The support-induction identity acts on four symbols, regardless of n.
    identity_tests=0
    for n in range(4,8):
        for aa,bb,cc,dd in itertools.permutations(range(n),4):
            def cyc(a,b,c):return [b if x==a else c if x==b else a if x==c else x for x in range(n)]
            g=cyc(aa,bb,cc);gp=cyc(dd,bb,cc);inv=[gp.index(x)for x in range(n)]
            assert [g[inv[x]]for x in range(n)]==cyc(aa,bb,dd);identity_tests+=1
    out=dict(status='PASS',small_full_support_groups=len(r['algebra']['groups']),
        selector_graphs=sum(x['graphs']for x in r['algebra']['classification']),even_pair_embeddings=4095,
        reachable_complete_message_collisions=4,orientation_double_cases=4095,support_identity_tests=identity_tests,
        general14claim_basis='Elementary support induction and motif embedding proof; not extrapolation of finite group tests.',
        sampling_census_independently_repeated=False,result_hash=sha(HERE/'result.json'),checker_hash=sha(Path(__file__)))
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))

if __name__=='__main__':main()
