"""Physical forward-deck replay of fitted keys and scope/coverage checks."""
import gzip,importlib.util,json,sys
from pathlib import Path

D=Path(__file__).resolve().parent;P=D.parent/'fork_reverse_join';sys.path.insert(0,str(P));import run as parent


def module(file):
    sp=importlib.util.spec_from_file_location(file+'_exception',D/(file+'.py'));m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m

def physical(initial,ct):
    d=initial.copy();hs=[]
    for c in ct:
        h=d.index(c);assert 0<=h<37;hs.append(h)
        d=d[37:]+d[:37] if h else d[82::-2]+d[1:82:2]
    return hs,d

def check_witness(w,op,rs,lf,ins,rt,reads):
    d=w['initial'];assert sorted(d)==list(range(83));_,fork=physical(d,op);assert fork==w['fork'];hsw,_=physical(d,op+rs[0]+lf[0]+[ins]+reads);hse,_=physical(d,op+rs[1]+lf[1]+rt[1]);assert hsw[:20]==hse[:20] and hsw[33:66]==hse[32:65] and [hsw[67:],hse[65:]]==w['heads'];return hsw[67:],hse[65:]

def stored(path,name):
    j=json.loads(path.read_bytes());assert all(parent.H((D.parents[1]/k).read_bytes())==v for k,v in j['hashes'].items());return j

def stats(rec,blob):
    assert parent.H(blob)==rec['status_sha'];rows=[list(map(int,l.split())) for l in blob.splitlines()];assert len(rows)==rec['arms'][0];s=[sum(r[i] for r in rows) for i in range(1,9)];assert s==rec['totals'] and s[0]+rec['skipped']==rec['arms'][0]*rec['arms'][1] and s[-1]==len(rec.get('keys',rec.get('witnesses',[])));assert rec['status']==('SAT' if s[-1] else 'NO' if not rec['skipped'] and s[-2]==0 else 'UNKNOWN')

def main():
    ordinary=module('run');sw=module('switch');r=stored(D/'result.json','ordinary');num=0;blind_inputs={}
    for tag,stage in r['cases'].items():
        for name,op,rs,lf,ins,rt,truth in ordinary.make():
            rec=stage[name];mask=rec['mask'];data=' '.join(map(str,op+sum(rs,[])+sum(lf,[])+[ins]+[v for i,v in enumerate(rt[0]) if mask>>i&1]+rt[1]));assert parent.H(data.encode())==rec['input_sha'];stats(rec,gzip.decompress((D/f'{tag}_{name}.gz').read_bytes()));
            for w in rec['keys']:
                reads=w['W_completion'];assert all(v==y or not (mask>>i&1) for i,(v,y) in enumerate(zip(reads,rt[0])));x,y=check_witness(w,op,rs,lf,ins,rt,reads);diff=[i for i in range(33) if x[i]!=y[i]];assert diff==([6] if tag=='one' else []) and all(x[i] and y[i] for i in diff);num+=1
            if truth:assert rec['status']=='SAT'
    stages=[]
    if (D/'switch.json').exists():
        j=stored(D/'switch.json','switch');sets=list(parent.datasets());e=sets[2][5][1];w=sets[2][5][0];pairs=list(zip(e,w));fixed=[i for i in range(83) if parent.G[i]==parent.A[i]];assert fixed==[15];diss=[]
        for i in range(7):
            if pairs[i] in pairs[:i]+pairs[i+1:]:continue
            if len(set(pairs[:i])&set(pairs[i+1:]))>len(fixed):continue
            diss.append(i)
        assert diss==[0,1,2];assert parent.inv(parent.G)[0] not in parent.inv(parent.A)[1:37]
        for p in j['cases']:
            b,flags,wz=p['b'],p['flags'],p['wzero'];out=[]
            for name,op,rs,lf,ins,rt,ids,truth in sets:
                if truth:rt=sw.plant(rs,lf,ins,rt,truth[-1],b,flags,wz)
                v=p['out'][name];data=' '.join(map(str,op+sum(rs,[])+sum(lf,[])+[ins]+sum(rt,[])));assert parent.H(data.encode())==v['input_sha'];stats(v,gzip.decompress((D/f'switch_{b}_{flags}_{wz}_{name}.gz').read_bytes()));
                for key in v['witnesses']:
                    x,y=check_witness(key,op,rs,lf,ins,rt,rt[0]);assert [i for i in range(33) if x[i]!=y[i]]==[b] and (x[b]==0)==bool(wz) and (y[b]==0)!=bool(wz) and sum((h==0)<<i for i,h in enumerate(x[:b]))==flags;num+=1
                if truth:assert v['status']=='SAT'
                else:out.append(v['status'])
            assert set(out)!={'SAT','NO'};stages.append([b,flags,wz,*out]);
        if not any('SAT' in x for x in stages):assert {(x[0],x[1],x[2]) for x in stages}=={(i,f,w) for i in diss for f in range(1<<i) for w in range(2)}
    hashes={p.name:parent.H(p.read_bytes()) for p in [D/'result.json',D/'PLAN.md',D/'run.py',Path(__file__),*( [D/'switch.json',D/'switch.py',D/'SWITCH_PLAN.md'] if stages else [])]};(D/'audit.json').write_text(json.dumps(dict(replays=num,phase_cases=stages,hashes=hashes),indent=1));print('Physical replays:',num,'switch cases:',len(stages))

if __name__=='__main__':main()
