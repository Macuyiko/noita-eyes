from packet_probe import *
V=Path(__file__)
M.fixed=base
answers={}
for c in range(83):
    M.D={**D,'W2':D['W2'][:3]+[c]}
    answers[c]=[]
    for flag in [False,True]:
        M.data=dict(ends={**m['ends'],'W2':4},triggers={**m['triggers'],'W2':[3] if flag else []})
        q=M.solve(p,range(len(base)),optional=set())
        assert not q['capped']
        if q['count']:answers[c].append(q)
print('possible',sum(bool(v) for v in answers.values()),[c for c,v in answers.items() if not v])
V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (V,C,J,K,V.with_name('packet_opt.py'),V.with_name('packet_probe.py'))},coordinates='W1 E2 full, W2 first three ordinary then raw3 probe',answers=answers))+'\n')
