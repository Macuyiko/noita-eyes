from flip_support import *
p=Path(__file__)
def main():
    d=json.loads(p.with_name('flip_audit.json').read_bytes())
    patterns=[sorted(list(map(tuple,cuts))+[(k,len(row))]) for cuts in d['weak'][2]['kept'] for k,row in data.items()]
    for cuts in combinations_with_replacement(segments(w),3):
        signs=[(-1)**sum(x==a for x,t in cuts[:i+1]) for i,(a,u) in enumerate(cuts)]
        if ok(data,w,cuts,signs):patterns.append(cuts)
    print('patterns',len(patterns),flush=True)
    p.with_suffix('.json').write_text(json.dumps(dict(triples=patterns,windows=WINDOWS,coordinates='raw zero-based header-inclusive. First tied endpoint strictly after flip, or panel length.',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in [p,CORPUS,p.with_name('flip_audit.json'),p.with_name('flip_cuts.py')]})))
    sets=[supports(data,w,c) for c in patterns]
    print('weak3',min(x[0].bit_count() for x in sets),Counter((bound(s,37),bound(s,60)) for s in sets))
if __name__=='__main__':main()
