from learn import *
def generate(name,i,s,k,count):
    rows=[r[1:29] for r in load_corpus().values()]
    _,_,_,*G=next(list(map(int,l.split())) for l in (ROOT/'experiments/r3_local_schedule/eyes.jobs').read_text().splitlines() if tuple(map(int,l.split()[:2]))==(i,s))
    E=__import__('track').Encoder(rows,k,s,G)
    labels=[c for c,n in Counter(sum(rows,[])).most_common()]+[x for x in range(83) if all(x not in r for r in rows)]
    for c in labels[:count]:E.track(c)
    with (HERE/(name+'.cnf')).open('w') as f:
        f.write(f'p cnf {E.vars} {len(E.clauses)}\n')
        f.writelines(' '.join(map(str,c))+' 0\n' for c in E.clauses)
    (HERE/(name+'.recipe')).write_text(json.dumps(dict(family=i,s=s,k=k,labels=labels[:count],variables=E.vars,clauses=len(E.clauses))))
if __name__=='__main__':generate(sys.argv[1],*(map(int,sys.argv[2:])))
