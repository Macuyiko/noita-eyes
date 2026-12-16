from header_deep import *
Q=Path(__file__)
def main():
    source=Q.with_name('three41hard.jsonl')
    dst=Q.with_suffix('.jsonl')
    covered={str(x['job']) for x in json.loads(s.P.with_suffix('.json').read_bytes())['records']}
    if dst.exists():covered.update(str(json.loads(z)['job']) for z in dst.read_text().splitlines())
    jobs=[]
    for i,line in enumerate(source.read_bytes().splitlines(keepends=True)):
        if not line.endswith(b'\n'):continue
        row=json.loads(line)
        if row[4]=='None' and str(row) not in covered:
            assert row[0]==0
            jobs.append((i+1000,row))
    print(len(jobs),'deeper cases',flush=True)
    with dst.open('a') as f,ProcessPoolExecutor(9) as pool:
        for v in pool.map(task,jobs):print(json.dumps(v),file=f,flush=True)
if __name__=='__main__':main()
