from track import *
def run():
    rows=[r[1:29] for r in load_corpus().values()]
    config={(i,s):(width,G) for line in (ROOT/'experiments/r3_local_schedule/eyes.jobs').read_text().splitlines() for i,s,width,*G in [map(int,line.split())]}
    labels=[c for c,n in Counter(sum(rows,[])).most_common(8)]
    results=[]
    for i,s,proved in [(1,23,15),(2,42,5),(3,13,7),(4,22,6)]:
        upper,G=config[i,s]
        ceiling=upper+1
        while ceiling-proved>1:
            k=(ceiling+proved)//2
            E=Encoder(rows,k,s,G)
            for c in labels:E.track(c)
            with Solver(name='cadical195',bootstrap_with=E.clauses) as solve:
                solve.conf_budget(4000);status=solve.solve_limited()
            results.append(dict(family=i,s=s,k=k,status=status))
            if status is False:
                proved=k
                name=f'wide{i}'
                with (HERE/(name+'.cnf')).open('w') as f:
                    f.write(f'p cnf {E.vars} {len(E.clauses)}\n')
                    f.writelines(' '.join(map(str,c))+' 0\n' for c in E.clauses)
                (HERE/(name+'.json')).write_text(json.dumps(dict(family=i,stride=s,width=k,labels=labels,variables=E.vars,clauses=len(E.clauses))))
            else:ceiling=k
        print(i,s,proved,upper,flush=True)
    (HERE/'widen.json').write_text(json.dumps(results))
if __name__=='__main__':run()
