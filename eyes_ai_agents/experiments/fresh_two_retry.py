from fresh_two import *
Z=Path(__file__)
def main():
    data=json.loads(C.read_bytes())['full']
    records=[]
    for src in json.loads(T.with_suffix('.json').read_bytes()):
        h=src['h'];gs=groups(data,h,policies(data)[1])
        def run(x):
            q,steps,_,_=x
            return [q,steps,*check(profile(gs,q),37,3000000)]
        with ThreadPoolExecutor(12) as pool:
            z=list(pool.map(run,[x for x in src['results'] if x[2]==-1]))
        print(h,Counter(x[2] for x in z),sum(x[3] for x in z),flush=True)
        records.append(dict(h=h,results=z))
        Z.with_suffix('.json').write_text(json.dumps(records))
if __name__=='__main__':main()
