from private_ring_break import *
def main():
    data=json.loads(CORPUS.read_bytes())['full']
    start=time.monotonic()
    info={}
    for dirty in ['W1','E2','E4','W4']:
        clean={k:data[k] for k in ('W1','E2','E4','W4') if k!=dirty}
        stats=[0]*7
        for g,x,y in cases(data,dirty):
            if test(clean,g,x,y,stats):raise ValueError((dirty,g,x,y))
            if time.monotonic()-start>480:raise TimeoutError
        info[dirty]=stats
        print(dirty,stats,time.monotonic()-start,flush=True)
    p=Path(__file__)
    prior=p.with_name('private_ring_break.json')
    p.with_suffix('.json').write_text(json.dumps(dict(cap=37,coordinates='raw zero-based header-inclusive, first changed phase at cut',info=info,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in [p,CORPUS,prior]}),indent=1))

if __name__=='__main__':main()
