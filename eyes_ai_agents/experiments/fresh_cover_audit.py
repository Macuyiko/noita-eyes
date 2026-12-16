from fresh_two import *
B=Path(__file__)
def main():
    universe=set()
    for a,b in itertools.combinations_with_replacement(range(83),2):
        for m in range(1,5):
            if (a*m+b*(5-m))%83==5:
                universe.update(itertools.permutations([a]*m+[b]*(5-m)))
    cases=schedules()
    assert universe==set(cases.values()) and len(cases)==1231
    pending={h:set(cases) for h in (0,1)}
    log=[]
    files=[C,B]
    for part in ('fresh_clock','fresh_inputs','fresh_inputs_scan','fresh_slots','fresh_controls','fresh_two','fresh_two_retry','fresh_hall','fresh_cover'):
        files.extend(p for ext in ('.py','.c','.json') if (p:=B.with_name(part+ext)).exists())
    for name in ('fresh_two','fresh_two_retry','fresh_hall','fresh_cover'):
        rows=json.loads(B.with_name(name+'.json').read_bytes())
        assert sorted(x['h'] for x in rows)==[0,1]
        for x in rows:
            h=x['h'];out={}
            for r in x['results']:
                if isinstance(r,list):
                    q,s,v,n=r
                    assert tuple(s)==cases[tuple(q)]
                else:q,v,n=r['q'],r['status'],r['nodes']
                assert v in (-1,0) and tuple(q) not in out
                out[tuple(q)]=v
            assert set(out)==pending[h]
            pending[h]={q for q in out if out[q]==-1}
            log.append((name,h,len(out),len(pending[h])))
    for h in pending:
        for predicate in (lambda s:0 in s,lambda s:len(set(s))==2 and max(Counter(s).values())==4,lambda s:len(set(s))==2 and max(Counter(s).values())==3):
            print(h,sum(predicate(s) for s in universe),sum(predicate(cases[q]) for q in pending[h]))
    print(log,len(set.union(*pending.values())),len(set.intersection(*pending.values())))
    obj=dict(coords='All exposed, zero based header inclusive, raw[h,end) all panels. 60 weak ties. No prediction.',k=37,stages_input_unknown=log,unknown={h:[cases[q] for q in sorted(v)] for h,v in pending.items()},sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
    B.with_suffix('.json').write_text(json.dumps(obj,indent=2))
if __name__=='__main__':main()
