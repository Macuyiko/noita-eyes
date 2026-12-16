import collections,hashlib,itertools,json
from fractions import Fraction
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()
fraction=lambda p:[p.numerator,p.denominator]

def consistent(types,word):
    mapping={}
    for v,c in zip(types,word):
        if v in mapping and mapping[v]!=c:return False
        mapping[v]=c
    return True

def pattern(word):return [word.index(c) for c in word]

def main():
    path=R/'data/corpus.json';corpus=json.loads(path.read_bytes());shape=corpus['full'];assert sum(map(len,shape.values()))==1036
    expanded={n:[2*c+j for c in shape[n][1:] for j in (0,1)] for n in corpus['names']};assert sum(map(len,expanded.values()))==2054 and set(v for row in expanded.values() for v in row)==set(range(166))
    cases=[]
    for n in (2,3):
        allmaps=list(itertools.product(range(n),repeat=4))
        for raw in itertools.product(range(2),repeat=2):
            types=[2*c+j for c in raw for j in (0,1)]
            for word in itertools.product(range(n),repeat=4):
                keys=[k for k in allmaps if tuple(k[v] for v in types)==word];unique=[k for k in keys if k[:2]!=k[2:]];ok=consistent(types,word);assert ok==bool(keys)
                cases.append(dict(alphabet=n,raw=raw,word=word,type_consistent=ok,distinct_pair_witness=bool(unique),bijective_pattern=pattern(types)==pattern(list(word))))
    assert len(cases)==388
    crp=[]
    for stream in ([0,1,2,3,0,1,2,3],[0,1,0,2,0,1,3,3]):
        frequencies=collections.Counter(stream)
        for beta in (Fraction(1,100),Fraction(1),Fraction(10)):
            by_totals={}
            for mapping in itertools.product(range(2),repeat=4):
                counts=collections.Counter();totals=collections.Counter();prob=Fraction(1)
                for v in stream:
                    char=mapping[v];prob*=((beta/4+counts[char,v])/(beta+totals[char]));counts[char,v]+=1;totals[char]+=1
                numerator=Fraction(1);denominator=Fraction(1)
                for v in range(4):
                    for k in range(frequencies[v]):numerator*=beta/4+k
                for char in range(2):
                    for k in range(totals[char]):denominator*=beta+k
                assert prob==numerator/denominator;signature=tuple(totals[c] for c in range(2))
                if signature in by_totals:assert by_totals[signature]==prob
                by_totals[signature]=prob;crp.append(dict(stream=stream,beta=fraction(beta),mapping=mapping,totals=signature,probability=fraction(prob),numerator=fraction(numerator),denominator=fraction(denominator)))
    assert len(crp)==96
    example=dict(types=[0,1,2,3],target='noon',key=list('noon'),pairs=['no','on']);assert consistent(example['types'],example['target']) and pattern(example['types'])!=pattern(list(example['target'])) and not consistent([0,1,0,1],'noon')
    sources=[dict(url='https://aclanthology.org/P11-1025.pdf',status='METHOD_SECTIONS_REVIEWED',authors='Sujith Ravi; Kevin Knight',year=2011),dict(url='https://aclanthology.org/C14-1218.pdf',status='METHOD_SECTIONS_REVIEWED',authors='Bradley Hauer; Ryan Hayward; Grzegorz Kondrak',year=2014),dict(url='https://dspace.ut.ee/items/806903ff-2f33-4676-a1be-5664bdb660b3',status='UNREVIEWED_FETCH_TIMEOUT',title='Solving a 750-Letter General Bigram Substitution Challenge')]
    deps=[P/'PLAN.md',P/'TOY_PLAN.md',P/'run.py',P/'open_snapshot.txt',P/'methods_snapshot.txt',P/'word_sampling_snapshot.txt']
    result=dict(corpus_sha256=sha(path),names=corpus['names'],sources=sources,expanded_types=expanded,expanded_sha256=hashlib.sha256(canonical(expanded)).hexdigest(),type_cases=cases,crp_cases=crp,example=example,hashes={p.name:sha(p) for p in deps})
    (P/'result.json').write_bytes(canonical(result)+b'\n');print('388 type cases;96 exact CRP cases;2054 expanded types; no recovery fits')

if __name__=='__main__':main()
