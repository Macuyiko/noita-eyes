import hashlib,importlib.util,itertools,json
from collections import defaultdict
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
spec=importlib.util.spec_from_file_location('current_book_gate',P.parent/'book_passage_prefix/run.py');book=importlib.util.module_from_spec(spec);spec.loader.exec_module(book)
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
NAMES=list(book.LENGTHS)

def gate(pool,depth,lengths):
    buckets=defaultdict(list)
    for key,text in sorted(pool.items()):
        for start in range(max(0,len(text)-min(lengths.values())+1)):
            buckets[text[start:start+depth]].append((key,start))
    candidates=[]
    for prefix,positions in sorted(buckets.items()):
        domains={n:{} for n in lengths}
        for key,start in positions:
            for n,size in lengths.items():
                if len(pool[key])-start>=size:domains[n].setdefault(pool[key][start+depth],[key,start])
        names=list(lengths)
        found=None
        for chars in itertools.product(*(sorted(domains[n]) for n in names)):
            if len(set(chars))==len(chars):
                found={n:domains[n][ch] for n,ch in zip(names,chars)};break
        if found is not None:candidates.append(dict(prefix=prefix,leaves=found))
    return dict(depth=depth,lengths=lengths,eligible_starts=sum(max(0,len(t)-min(lengths.values())+1) for t in pool.values()),candidates=candidates)

def main():
    # Synthetic inputs are provided directly to the source gate; they never
    # replace the full analysis corpus or pretend to be natural language.
    fixtures=[]
    for depth in [18,22]:
        lengths=dict(A=96,B=100,C=115);pool={n:'x'*depth+ch+str(i)*(size-depth-1) for i,((n,size),ch) in enumerate(zip(lengths.items(),'abc'))}
        positive=gate(pool,depth,lengths);assert positive['candidates']
        damaged={n:('x'*depth+('a' if n=='C' else t[depth])+t[depth+1:]) for n,t in pool.items()}
        negative=gate(damaged,depth,lengths);assert not negative['candidates']
        copies=gate({str(i):pool['C'] for i in range(3)},depth,lengths);assert not copies['candidates']
        fixtures.append(dict(pool=pool,damaged=damaged,positive=positive,negative=negative,copies=copies,input_sha256=sha(canonical(pool))))
    cp=R/'data/corpus.json';raw=cp.read_bytes();full=json.loads(raw)['full'];assert sha(raw)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276' and sum(map(len,full.values()))==1036
    assert all(row[1:3]==[66,5] for row in full.values())
    source=P.parent/'book_source/resources/common.csv'
    # Reuse only the small current source normalizer, not an old solver stack.
    import csv,io
    data=source.read_bytes();assert sha(data)=='85e79ba15f8ce99449206500a7cc94c63154d4de37d34b049a71cedaa7119a0a'
    reader=csv.reader(io.StringIO(data.decode('utf-8-sig'),newline=''));header=next(reader);assert header.count('en')==1;column=header.index('en')
    fields={}
    for row in reader:
        if row and ('book' in row[0].lower() or 'tablet' in row[0].lower()):assert row[0] not in fields;fields[row[0]]=row[column]
    assert len(fields)==63
    profiles={}
    for mode in ['letters','space','printable']:
        pool={k:book.normalize(t,mode) for k,t in fields.items()};cases=[]
        for h in [1,3]:
            bodies={n:row[h:] for n,row in full.items()};forks={}
            for label,names in [('P',['E1','W1','E2']),('Q3',['E4','W4','E5'])]:
                ds={book.lcp(bodies[a],bodies[b]) for a,b in itertools.combinations(names,2)};assert len(ds)==1;depth=ds.pop()
                forks[label]=gate(pool,depth,{n:len(bodies[n]) for n in names})
            cases.append(dict(header_cells=h,body_cells=sum(map(len,bodies.values())),forks=forks))
        profiles[mode]=dict(pool_sha256=sha(canonical(pool)),cases=cases)
    deps=[cp,source,P.parent/'book_passage_prefix/run.py',P/'PLAN.md',Path(__file__)]
    result=dict(dependencies={str(p.relative_to(R)):sha(p.read_bytes()) for p in deps},profiles=profiles,fixtures=fixtures,interpretation='Necessary local source forks only; three-cell metadata is an exposed-data hypothesis, not an established framing. Missing forks exclude this exact source/profile/common-reset model. No plaintext, key or alphabet bound.')
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({mode:[dict(header_cells=c['header_cells'],counts={k:len(v['candidates']) for k,v in c['forks'].items()}) for c in rec['cases']] for mode,rec in profiles.items()}))
if __name__=='__main__':main()
