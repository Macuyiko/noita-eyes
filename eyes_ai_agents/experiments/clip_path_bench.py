from clip_path import *
B=Path(__file__)
rng=random.Random(2139)
rows=json.loads(C.read_bytes())['full']
stream=b''.join(bytes(rng.sample(range(83),5)) for _ in range(50000))
out={}
for p in (3,8,19):
    out[p],_=stage(rows,stream,5,p,[2000,30000])
B.with_suffix('.json').write_text(json.dumps(dict(seed=2139,scope='timing only, same sample of 50000 ordered five-sets with replacement across trials, raw[1,end), zero based header inclusive, all exposed',sample=hashlib.sha256(stream).hexdigest(),results=out,hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in [B,C,J,J.with_suffix('.c')]}),indent=1))
