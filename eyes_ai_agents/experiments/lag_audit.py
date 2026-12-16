from branch_phase import *
import lag_maybe,lag_max
f=Path(__file__)
def main():
    assert D['W2'][21]==D['W2'][23]==12
    grid={(s,t)for s in range(28,42)for t in range(s)}
    for s in range(1,28):assert all((i+2*s)%83>=s for i in range(s))
    files=[f,C]+[f.with_name(name+'.py')for name in ['branch_phase','branch_min','lag_max','lag_maybe','lag_track','lag_trig','lag_victim','lag_free','lag_slot']]
    res={}
    for mod in (lag_max,lag_maybe):
        for base in (1,0):
            p=f.with_name(mod.__name__+'_'+str(base)+'.jsonl')
            files.append(p)
            allrows=list(map(json.loads,p.read_text().splitlines()))
            plain=[q for q in allrows if not q['plant']]
            pos=[q for q in allrows if q['plant']]
            assert all(q['base']==base for q in allrows)
            assert len(plain)==len(grid) and {(q['s'],q['t']) for q in plain}==grid
            assert all(q['status']=='False'for q in plain)
            assert len(pos)==42 and all(q['status']=='True'for q in pos)
            swaps=skips=0
            for q in pos:
                s,t=q['s'],q['t']
                data,d,inputs=mod.simulate(s,{t},2238+s*83+t,base)
                for k,r in data.items():
                    state=[d.index(c)for c in range(83)];p0=None
                    for i in range(base,40):
                        h=state[r[i]]
                        assert h==inputs[k,i]
                        if p0!=None and h==t:
                            if mod==lag_max or sum(D[k][base:i+1])%3:
                                state=[h if v==p0 else p0 if v==h else v for v in state]
                                swaps+=h!=p0
                            else:skips+=h!=p0
                        state=[(v+s)%83 for v in state];p0=h
            res[p.name]=dict(excluded=len(plain),controls=len(pos),max_conflicts=max(q['conflicts']for q in plain),swaps=swaps,skips=skips)
    print(res)
    files.extend(f.parent.glob('lag_trig_*.json'))
    files.extend(f.parent.glob('lag_track_*.json'))
    files.extend(f.parent.glob('lag_victim_*.json'))
    files.extend(f.parent.glob('lag_free_*.json'))
    res.update(coordinates='raw zero-based header-inclusive [base,40)',hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest()for v in files})
    f.with_suffix('.json').write_text(json.dumps(res,indent=2))
if __name__=='__main__':main()
