from merge import *
def exact():
    data={}
    for file in ['cap26','rest26','extra26']:
        new=masks(file+'.masks')
        assert data.keys().isdisjoint(new)
        data.update(new)
    assert set(data)=={(d,s) for d in range(1,83) for s in range(83)}
    assert all(k==26 for k,v in data.values())
    return data
if __name__=='__main__':
    data=exact()
    (HERE/'all_second.in').write_text(''.join(f'{d} {s} 26 {mode} {i} -1\n' for (d,s),(k,v) in sorted(data.items()) for mode in [2,3] for i in range(83) if v[mode-1]>>i&1))
    print([sum(bool(v[j]) for k,v in data.values()) for j in range(3)])
