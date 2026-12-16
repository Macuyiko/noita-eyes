import collections,hashlib,itertools,json
from fractions import Fraction
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()

def main():
    r=json.loads((P/'result.json').read_bytes());corpus=json.loads((R/'data/corpus.json').read_bytes());assert sha(R/'data/corpus.json')==r['corpus_sha256'] and r['names']==corpus['names']
    for name,digest in r['hashes'].items():assert sha(P/name)==digest
    expanded={}
    for name in corpus['names']:
        row=corpus['full'][name];left=[]
        for c in row[1:]:left.append(c*2);left.append(c*2+1)
        expanded[name]=left
        assert [v//2 for v in left[::2]]==row[1:] and all(b==a+1 for a,b in zip(left[::2],left[1::2]))
    assert expanded==r['expanded_types'] and hashlib.sha256(canonical(expanded)).hexdigest()==r['expanded_sha256'] and sum(map(len,expanded.values()))==2054
    keys={(n,raw,word) for n in (2,3) for raw in itertools.product(range(2),repeat=2) for word in itertools.product(range(n),repeat=4)};assert len(keys)==len(r['type_cases'])==388
    valid=unique=pattern_omissions=0
    for item in r['type_cases']:
        n=item['alphabet'];raw=tuple(item['raw']);word=tuple(item['word']);assert (n,raw,word) in keys;keys.remove((n,raw,word));models=[]
        # Enumerate full two-codeword tables directly, rather than endpoint maps.
        for pair0,pair1 in itertools.product(list(itertools.product(range(n),repeat=2)),repeat=2):
            table=(pair0,pair1);decoded=table[raw[0]]+table[raw[1]]
            if decoded==word:models.append(pair0!=pair1)
        assert item['type_consistent']==bool(models) and item['distinct_pair_witness']==any(models)
        types=[raw[0]*2,raw[0]*2+1,raw[1]*2,raw[1]*2+1];equivalent=all((types[a]==types[b])==(word[a]==word[b]) for a in range(4) for b in range(4));assert item['bijective_pattern']==equivalent
        valid+=bool(models);unique+=any(models);pattern_omissions+=bool(models) and not equivalent
    assert not keys
    assert len(r['crp_cases'])==96;seen=set();numerators={};by_totals={}
    for item in r['crp_cases']:
        stream=item['stream'];beta=Fraction(*item['beta']);mapping=item['mapping'];identifier=(tuple(stream),beta,tuple(mapping));assert identifier not in seen;seen.add(identifier);rows={a:[v for v in stream if mapping[v]==a] for a in range(2)};prob=Fraction(1)
        for char,events in rows.items():
            counts=collections.Counter()
            for i,v in enumerate(events):prob*=(4*counts[v]+beta)/(4*(i+beta));counts[v]+=1
        assert prob==Fraction(*item['probability']);totals=tuple(len(rows[c]) for c in range(2));assert totals==tuple(item['totals']);numerator=Fraction(*item['numerator']);denominator=Fraction(*item['denominator']);assert prob==numerator/denominator
        key=tuple(stream),beta
        if key in numerators:assert numerators[key]==numerator
        numerators[key]=numerator;group=key+(totals,)
        if group in by_totals:assert by_totals[group]==prob
        by_totals[group]=prob
    expected={(tuple(stream),beta,mapping) for stream in ([0,1,2,3,0,1,2,3],[0,1,0,2,0,1,3,3]) for beta in (Fraction(1,100),Fraction(1),Fraction(10)) for mapping in itertools.product(range(2),repeat=4)};assert seen==expected
    e=r['example'];assert e['types']==[0,1,2,3] and e['target']=='noon' and e['key']==list('noon') and e['pairs']==['no','on']
    for filename,anchors in [('open_snapshot.txt',['P11-1025.pdf','C14-1218.pdf','Timeout fetching']),('methods_snapshot.txt',['type sampling','Pattern-equivalence','transpositions']),('word_sampling_snapshot.txt',['word boundary','sampling operator','0.9, 0.1'])]:
        text=(P/filename).read_text(encoding='utf-8');assert all(anchor in text for anchor in anchors)
    assert [s['status'] for s in r['sources']]==['METHOD_SECTIONS_REVIEWED','METHOD_SECTIONS_REVIEWED','UNREVIEWED_FETCH_TIMEOUT']
    receipt=dict(status='PASS',expanded_body_cells=2054,raw_total=1036,toy_type_cases=388,type_consistent_cases=valid,distinct_pair_cases=unique,valid_cases_excluded_by_bijective_pattern=pattern_omissions,exact_fraction_crp_cases=96,result_sha256=sha(P/'result.json'),checker_sha256=sha(Path(__file__)),scope='Exact finite reduction/type-consistency/channel-factorization and retained source-text anchor/hash audit; no replication of published solver or Eyes recovery')
    (P/'check.json').write_bytes(json.dumps(receipt,indent=2).encode()+b'\n');print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()
