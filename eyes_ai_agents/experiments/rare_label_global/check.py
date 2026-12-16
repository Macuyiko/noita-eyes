from run import *
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    path=ROOT/'data/corpus.json';data=json.loads(path.read_text());rows=[data['full'][n] for n in data['names']]
    assert sum(map(len,rows))==1036
    def qualifying(rs):return [c for c in range(83) if max(r.count(c) for r in rs)<=1]
    assert qualifying(rows)==[0,27]
    output={}
    for k in [0,1]:
        fixed,chunks=setup(rows,k)
        for size,ss in chunks.items():
            for n,t,z in ss:
                assert (t==0 or fixed[n][t-1]) and (z==len(rows[n]) or fixed[n][z])
        with (HERE/f'case{k}.sample').open() as f:
            for t in range(0,50000,500):
                assert int(next(f))==t
                draw=[list(map(int,next(f).split())) for _ in rows]
                assert [len(r) for r in draw]==list(map(len,rows))
                assert Counter(sum(draw,[]))==Counter(sum(rows,[]))
                for n,row in enumerate(draw):
                    assert all(x!=y for x,y in zip(row,row[1:]))
                    assert all(x==rows[n][j] for j,x in enumerate(row) if fixed[n][j])
                for ss in chunks.values():
                    assert Counter(tuple(draw[n][t:z]) for n,t,z in ss)==Counter(tuple(rows[n][t:z]) for n,t,z in ss)
                assert set(qualifying(draw))==set(range(83)).difference({c for r in draw for c,v in Counter(r).items() if v>1})
        text=(HERE/f'case{k}.count').read_text().splitlines()
        named,zero,other=map(int,text[0].split());hist=dict(tuple(map(int,r.split())) for r in text[1:])
        assert sum(hist.values())==50000
        output[k]=dict(histogram=hist,any_pair=sum(n for j,n in hist.items() if j>=2),named_pair=named,zero=zero,label27=other,
            movable=sum(len(ss)*s for s,ss in chunks.items()),movable_rare={x:sum(not fixed[n][j] for n,row in enumerate(rows) for j,c in enumerate(row) if c==x) for x in [0,27]})
    result=dict(corpus_sha256=sha(path),coordinates='zero-based, header-inclusive, half-open',seeds=[102500,102501],observed={c:[(data['names'][i],j) for i,r in enumerate(rows) for j,x in enumerate(r) if x==c] for c in [0,27]},controls=output,
        hashes={p.name:sha(p) for p in HERE.iterdir() if p.is_file() and p.suffix in ('.py','.cpp','.in','.count','.sample')})
    (HERE/'result.json').write_text(json.dumps(result,indent=2));print(output)
if __name__=='__main__':main()
