from phrase_orbit import *
a=data()
for i in [41,45,48,50,53,56]:
    b=setup(a,i)
    Path(f'tmp/orbit_mask{i}.txt').write_text('\n'.join(b))
    obs=[(D[k][t],w[t-1],t-24)for k,w in W.items()for t in range(24,i+1+5*(k=='E2'))]
    Path(f'tmp/orbit_obs{i}.txt').write_text('\n'.join(' '.join(map(str,v))for v in obs))
    if i!=41:
        with open(f'tmp/orbit_obs{i}.txt')as inp,open(f'tmp/orbit_result{i}.txt','w')as out:
            subprocess.run(['tmp/phrase_orbit_extend.exe',str(prev),str(i)],stdin=inp,stdout=out,check=True)
        if not Path(f'tmp/orbit_result{i}.txt').stat().st_size:break
    prev=i
