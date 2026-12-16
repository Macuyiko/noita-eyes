from branch_extend import *
import branch_eleven as be
B=Path(__file__)
def run(t):
    be.weak=lambda d:trim()+[(('W1',i),('W1',i+30)) for i in range(60,64) if i!=t]
    data=[be.build(D,t,u,z)[2]for u in (25,26,27) for z in (10,11,12)]
    subprocess.run(['tmp/branch_joint.exe'],input=(str(len(data))+'\n'+'\n'.join(data)+'\n').encode(),check=True)
    file=Path('tmp/branch_joint_best.txt')
    lines=file.read_text().splitlines();i,r=map(int,lines[0].split());assert r==0
    file=Path(f'tmp/branch_triple{t}.txt')
    file.write_text('\n'.join([f'{i+9*(t-60)} 0']+lines[1:]))
    return construct(file)
def audit(o,t):
    e=check(o)
    assert e['W1']==[3,t]
    tp=o['inputs']
    assert all(tp[k][i-1]==tp[l][j-1]for (k,i),(l,j)in trim())
    allp=[((k,i+z),(l,j+z))for k,i,l,j,n in windows.values()for z in range(n)]
    extra=[(a,b)for a,b in allp if (a,b)not in trim()and tp[a[0]][a[1]-1]==tp[b[0]][b[1]-1]]
    print(t,len(extra),extra,flush=True)
    return extra
if __name__=='__main__':
    buf={}
    for t in range(60,64):
        try:o=run(t)
        except AssertionError:continue
        buf[t]=dict(key=o,extra=audit(o,t))
        B.with_suffix('.json').write_text(json.dumps(buf))

