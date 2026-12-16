from hold2_walk import *
src=Path(__file__)
exe=src.parents[1]/'tmp'/'hold2_clock.exe'
def grid():
    return [(x,y,z) for x in range(31)for y in range(36)if x-y<=18 and y-x<=23 for z in range(-6,12)]
def sweep():
    s=subprocess.check_output([exe],input=''.join(f'{a} {b}\n'for a,b in pairs).encode()).splitlines()
    assert len(s)==83
    return [bytes.fromhex(v.decode()) for v in s]
def decode(r):
    assert len(r)==2*len(G)
    return {t:(l+256*(h&1),h>>1) for t,l,h in zip(G,r[::2],r[1::2])if l or h&1}
G=grid()
if __name__=='__main__':
    import subprocess
    data=sweep()
    src.with_suffix('.bin').write_bytes(b''.join(data))
    print(len(G))
    rows=[]
    for p,r in zip(pairs,data):
        t=decode(r)
        rows.append((len(t),p,*[len(set(u[i]for u in t))for i in range(3)],sum((m&56)==m for m,_ in t.values()),sum((m&146)==m for m,_ in t.values())))
    print(sorted(rows)[:5],sorted(rows)[-4:])
    print(Counter(r[2:5]for r in rows),sum(r[0]for r in rows))
