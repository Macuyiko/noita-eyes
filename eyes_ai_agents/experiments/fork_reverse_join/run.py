import array,gzip,hashlib,json,os,random,subprocess,tempfile,time
from pathlib import Path

D=Path(__file__).resolve().parent;ROOT=D.parents[1];OLD=D.parent/'fork_physical';FILE=ROOT/'data/corpus.json';H=lambda b:hashlib.sha256(b).hexdigest();IMG='sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06'
I=list(range(83));A=[(i+37)%83 for i in I];G=list(range(82,-1,-2))+list(range(1,82,2));inv=lambda p:[p.index(i) for i in I]

def enc(d,hs):
    o=[]
    for h in hs:o.append(d[h]);d=[d[k] for k in (G if h==0 else A)]
    return o

def decode(pos,ct):
    hs=[];rev=[inv(A),inv(G)]
    for c in ct:
        h=pos[c];assert h<37;hs.append(h);pos=[rev[int(h==0)][x] for x in pos]
    return hs,pos

def validate(op,rs,left,ins,right,mask,pre,mode,suf,deck):
    s=deck[:];oh=[]
    for c in op[::-1]:
        j=s.index(c);assert j==41 or j>=47;u=G if j==41 else A;oh.append(u[j]);s=[s[k] for k in inv(u)]
    ix=inv(s);w,wp=decode(ix,op+rs[0]+left[0]+[ins]+right[0]);e,ep=decode(ix,op+rs[1]+left[1]+right[1]);assert w[:20]==e[:20]==oh[::-1] and w[33:66]==e[32:65] and w[67:]==e[65:]
    bits=lambda row:sum((h==0)<<i for i,h in enumerate(row));assert mask==bits(w[20:33])<<12|bits(e[20:32]);assert bits(w[33:50])==pre and bits(w[50:66])==suf and (w[66]==0)==mode
    return s

def datasets():
    p=json.loads(FILE.read_bytes())['full'];assert sum(map(len,p.values()))==1036;old=json.loads((OLD/'opening_result.json').read_bytes());ms=array.array('I',gzip.decompress((OLD/'open_joint_masks.u32.gz').read_bytes()));assert H(ms.tobytes())=='3ad5e50cf5a91b048cf84b3240db7b37c13f1beb9e97a427ec3cd2bb89ddaa0f';r=random.Random(118890);rho=r.sample(I,83);r2=random.Random(118891);r3=random.Random(118893)
    for i in (0,1):
        name='plant'+str(i);deck=r.sample(I,83);pr=[[0 if r.random()<.2 else r.randrange(1,37) for _ in range(n)] for n in (13,12)];sh=[0 if r2.random()<.2 else r2.randrange(1,37) for _ in range(33)];rh=[0 if r3.random()<.2 else r3.randrange(1,37) for _ in range(33)];w=enc(deck,pr[0]+sh+[0 if i else 19]+rh);e=enc(deck,pr[1]+sh+rh);bs=lambda v:sum((x==0)<<j for j,x in enumerate(v));code=(bs(pr[0])<<12)|bs(pr[1]);truth=(code,bs(sh[:17]),i,bs(sh[17:]),deck);pool=sorted(set(ms)|{code});random.Random(118896).shuffle(pool);yield name,old['cases'][name]['opening'],[w[:13],e[:12]],[w[13:46],e[12:45]],w[46],[w[47:],e[45:]],pool,truth
    ms=list(ms);random.Random(118896).shuffle(ms)
    for name,mp in [('Eyes',I),('rename',rho)]:
        cv=lambda row:[mp[x] for x in row];yield name,cv(p['E5'][1:21]),[cv(p['W4'][21:34]),cv(p['E5'][21:33])],[cv(p['W4'][34:67]),cv(p['E5'][33:66])],mp[p['W4'][67]],[cv(p['W4'][68:101]),cv(p['E5'][66:99])],ms,None

def main():
    files=[D/'PLAN.md',D/'bridge.cpp',D/'seam.hpp',Path(__file__),FILE,OLD/'open_joint_masks.u32.gz',OLD/'opening_result.json'];res=dict(hashes={p.name:H(p.read_bytes()) for p in files},cases={})
    with tempfile.TemporaryDirectory(dir=Path(os.environ['LOCALAPPDATA'])/'Temp/opencode') as temp:
        t=Path(temp);native=lambda exe,*args:subprocess.check_output(['docker','run','--rm','--cpus=12','-e','OMP_STACKSIZE=32M','--mount',f'type=bind,source={temp},target=/w','-w','/w','--entrypoint',exe,IMG,*map(str,args)],text=True,timeout=420)
        for p in files[1:3]:(t/p.name).write_bytes(p.read_bytes());
        native('g++','-Wall','-std=c++17','-O3','-fopenmp','bridge.cpp','-o','scan')
        for name,op,rs,lf,ins,rt,ids,truth in datasets():
            data=' '.join(map(str,op+sum(rs,[])+sum(lf,[])+[ins]+sum(rt,[])));(t/'data').write_text(data);(t/'masks').write_bytes(array.array('I',ids).tobytes());st=time.monotonic();print('start',name,flush=True);out=native('/w/scan',300,0);rows=[list(map(int,line.split())) for line in (t/'status').read_text().splitlines()];lib=[tuple(map(int,l.split())) for l in (t/'library').read_text().splitlines()];hits=[]
            assert [r[0] for r in rows]==ids and len(set(lib))==len(lib)
            for l in (t/'hits').read_text().splitlines():
                code,pre,z,suf,*deck=map(int,l.split());ini=validate(op,rs,lf,ins,rt,code,pre,z,suf,deck);hits.append(dict(mask=code,prefix=pre,mode=z,suffix=suf,initial=ini,fork=deck))
            if truth:
                assert (truth[2],truth[3]) in lib;validate(op,rs,lf,ins,rt,*truth);assert not any(r[:2]==[truth[0],0] for r in rows)
            rec=dict(seconds=round(time.monotonic()-st,2),input_sha=H(data.encode()),library_modes=[sum(z==v for z,m in lib) for v in (0,1)],statuses=[sum(r[1]==v for r in rows) for v in range(4)],work=[sum(r[c] for r in rows) for c in range(2,7)],witnesses=hits)
            for key in ('library','status'):
                b=(t/key).read_bytes();(D/f'{name}_{key}.gz').write_bytes(gzip.compress(b,mtime=0));rec[key+'_sha']=H(b)
            res['cases'][name]=rec;(D/'result.json').write_text(json.dumps(res,indent=1));print(name,rec['library_modes'],rec['statuses'],rec['work'],rec['seconds'],flush=True)
            if truth and not hits:raise RuntimeError('No plant recovery: target gated')

if __name__=='__main__':main()
