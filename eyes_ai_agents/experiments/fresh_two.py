from fresh_slots import *
T=Path(__file__)
def schedules(n=83):
    # Different labelings of the two steps are covered by fixing phase 0 to use step a.
    cases={}
    for mask in range(0,32,2):
        m=mask.bit_count()
        for b in range(n):
            a=((5-m*b)*pow(5-m,-1,n))%n
            moves=tuple(b if mask>>i&1 else a for i in range(5))
            q=tuple((sum(moves[:i])-i)%n for i in range(1,5))
            cases[q]=moves
    return cases
def profile(gs,q):
    part=[]
    for p,s in gs:
        def form(x):return ((x[0]+sum(c*y for c,y in zip(x[2:],q)))%83,0,0,0,0,0)
        part.append(({a:form(b) for a,b in p.items()},set(map(form,s))))
    return sorted(part,key=lambda z:len(z[1]),reverse=True)
def main():
    data=json.loads(C.read_bytes())['full']
    cases=schedules();print(len(cases),flush=True)
    records=[]
    for h in (1,0):
        gs=groups(data,h,policies(data)[1])
        def run(q):
            g=profile(gs,q)
            v=check(g,37,60000)
            return [q,cases[q],*v]
        with ThreadPoolExecutor(12) as pool:
            z=list(pool.map(run,cases))
        print(h,Counter(x[2] for x in z),sum(x[3] for x in z),flush=True)
        records.append(dict(h=h,results=z))
        T.with_suffix('.json').write_text(json.dumps(records))
if __name__=='__main__':main()
