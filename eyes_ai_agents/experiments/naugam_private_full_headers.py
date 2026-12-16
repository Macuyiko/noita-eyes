"""Independently replay complete panels including raw0, warm-starting with body fits."""
from naugam_private_full_panels import np, json, ThreadPoolExecutor, Path, sha256, seek, replay

def prepend(body,header):
    # Inverse of the physical update with unrestricted head.
    d=body[8:]+body[:8]
    j=d.index(header);h=(j-33)%83
    d[h],d[j]=d[j],d[h]
    return d

if __name__=="__main__":
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'naugam_private_full_panels.json',here/'naugam_private_full_panels.py',Path(__file__)]
    rows=json.loads(files[0].read_bytes())['full']
    pre=json.loads(files[1].read_bytes())['results']
    rng=np.random.default_rng(2010)
    out={}
    with ThreadPoolExecutor(12) as pool:
        for name,row in rows.items():
            base=prepend(pre[name]['deck'],row[0])
            assert replay(base,row)[1:]==pre[name]['heads']
            best=base.copy();cost=sum(max(0,h-40) for h in replay(best,row))
            ws=np.array(row)
            for batch in range(12):
                if cost==0:break
                starts=[np.array(best)]*6+[np.array(base)]*3+[rng.permutation(83) for _ in range(3)]
                fits=list(pool.map(lambda i:seek(ws,2010+12*batch+i,starts[i]),range(12)))
                new,score=min(fits,key=lambda v:v[1])
                h=replay(new.tolist(),row)
                trial=sum(max(0,x-40) for x in h)
                if trial<cost:best=new.tolist();cost=trial
            heads=replay(best,row)
            out[name]=dict(deck=best,heads=heads,shade=cost,legal=max(heads)<41)
            print(name,cost,flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,coordinates='All raw[0,end) separately; inverse of header operation gives body deck at raw1. Up to 144 warm or independent restarts when inverse update needs improvement; fitted full data.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
