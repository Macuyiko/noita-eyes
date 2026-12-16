from clip_joint import *
R=Path(__file__)
if __name__=='__main__':
    jobs=[(s,q) for s,q,v,*_ in json.loads(J.with_suffix('.json').read_bytes()) if v]
    def run(x):return test(x,37,1000000000,7)
    with ThreadPoolExecutor(12) as pool:
        out=list(pool.map(run,jobs))
    print(Counter(x[2] for x in out),max(x[3] for x in out))
    R.with_suffix('.json').write_text(json.dumps(out))
