from controls import *
def main():
    rows=list(json.loads((ROOT/'data/corpus.json').read_bytes())['full'].values())
    ctrl=json.loads((HERE/'controls.json').read_bytes());plant=[trace(ctrl['chart'],w,ctrl['deck']) for w in ctrl['words']]
    cases=[]
    for k in [2,3,4]:
        for a in [0,3]:
            tag=('raw3' if a else '')+'k'+str(k)
            path=HERE/(tag+'.sets');cnt=sum(1 for _ in path.open())
            indices=set(random.Random(100500+k+a).sample(range(cnt),min(cnt,32)))
            with path.open() as f:
                for j,line in enumerate(f):
                    if j in indices:cases.append((k,tuple(map(int,line.split())),[r[a:] for r in rows],0))
    for g in ctrl['expected']:
        if len(g)==9:cases.append((4,tuple(sorted(g)),plant,1))
    lines=[]
    for k,g,rs,expected in cases:
        trace_rows=[[g.index(c) for c in r if c in g] for r in rs]
        lines.append(' '.join(map(str,[k,len(rs),*[v for r in trace_rows for v in [len(r),*r]]])))
    cmd=['docker','run','--rm','-i','--entrypoint','/case/oracle','-v',str(HERE)+':/case','eyes-kissat-proof-n859']
    result=subprocess.run(cmd,text=True,input='\n'.join(lines)+'\n',capture_output=True,check=True)
    expected=[v for _,_,_,v in cases];got=list(map(int,result.stdout.split()))
    assert got==expected
    (HERE/'oracle.json').write_text(json.dumps(dict(cases=len(cases),positive=sum(expected),sample=[(k,g) for k,g,_,_ in cases])))
    print('independent',len(cases),sum(expected))
if __name__=='__main__':main()
