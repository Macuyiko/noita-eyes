import gzip,json,os,subprocess,tempfile,time,sys
from pathlib import Path
D=Path(__file__).resolve().parent;PR=D.parent/'fork_reverse_join';sys.path.insert(0,str(PR))
import boundary as old
from boundary import A,G,H,IMG,FILE,decode,enc,inv,datasets

def rep(src,a,b):
    assert src.count(a)==1,a
    return src.replace(a,b)

def generate(t):
    old.sources(t);p=t/'independent.cpp';s=p.read_text();s=rep(s,'struct Suffix{','int site,early,wzero;Perm delta;\nstruct Suffix{');s=rep(s,'ch=compose(wframe,inverse(at))','ch=compose(wframe,compose(delta,inverse(at)))');s=rep(s,'auto rel=compose(compose(w,perm[insmode]),inverse(e));','''w=compose(w,perm[insmode]);auto before=compose(w,inverse(e));
    for(int i=0;i<=site;i++){int wz=i==site?wzero:(early>>i)&1,ez=i==site?!wzero:wz;
       allow[rights[0][i]]&=convert(wz?1:nonzero,w);allow[rights[1][i]]&=convert(ez?1:nonzero,e);if(!allow[rights[0][i]]||!allow[rights[1][i]])return false;
       e=compose(e,perm[ez]);w=compose(w,perm[wz]);}auto rel=compose(w,inverse(e));''');s=rep(s,'for(auto [x,y]:late)phys::edge(g,x,y,rel);','for(int i=0;i<site;i++)phys::edge(g,rights[1][i],rights[0][i],before);for(auto [x,y]:late)phys::edge(g,x,y,rel);');s=rep(s,'fit.finish(0,0,zeroId,e,dom)','fit.finish(0,site+1,zeroId,e,dom)');p.write_text(s)
    p=t/'s.cpp';s=p.read_text();s=rep(s,'int useOpening=1;reveal=atoi(argv[2]);','int useOpening=1;reveal=33;site=atoi(argv[2]);early=atoi(argv[4]);wzero=atoi(argv[5]);');s=rep(s,'if(i<reveal)newp[rights[1][i]]=rights[0][i];','if(i>site){int &v=newp[rights[1][i]];if(v>=0&&v!=rights[0][i])abort();v=rights[0][i];}');s=rep(s,'v=back(v,rights[side][i],c);','''{int x=rights[side][i];if(i>site)v=back(v,x,c);else{int z=i==site?(side?!wzero:wzero):(early>>i)&1;v=convert(v,perm[z])&(x==c?(z?1:nonzero):(z?whole^1:whole));}}''');s=rep(s,'build_suffix();index_lib();','''Perm T=zeroId;for(int j=0;j<site;j++)T=compose(T,perm[early>>j&1]);delta=compose(T,compose(perm[wzero],compose(undo[!wzero],inverse(T))));build_suffix();index_lib();''');p.write_text(s);return {f:H((t/f).read_bytes()) for f in ['s.cpp','independent.cpp','bridge.cpp','seam.hpp']}

def sources(t):
    hashes=generate(t);p=t/'s.cpp';s=rep(p.read_text(),'T t;t.code=m;', 'struct T t;t.code=m;');p.write_text(s);hashes[p.name]=H(p.read_bytes());return hashes

def plant(rs,lf,ins,rt,deck,b,flags,wz):
    _,wp=decode(inv(deck),rs[0]+lf[0]+[ins]);_,ep=decode(inv(deck),rs[1]+lf[1]);hs=decode(ep,rt[1])[0]
    for i in range(b):hs[i]=0 if flags>>i&1 else hs[i] or 11
    w,e=hs.copy(),hs.copy();w[b]=0 if wz else 14;e[b]=21 if wz else 0
    return [enc(inv(wp),w),enc(inv(ep),e)]

def replay(deck,op,rs,lf,ins,rt,code,pre,tail,b,flags,wz):
    s=deck[:]
    for c in op[::-1]:
        j=s.index(c);assert j==41 or j>=47;s=[s[k] for k in inv(G if j==41 else A)]
    w,wp=decode(inv(s),op+rs[0]+lf[0]+[ins]+rt[0]);e,ep=decode(inv(s),op+rs[1]+lf[1]+rt[1]);assert decode(inv(s),op)[1]==inv(deck);bits=lambda x:sum((z==0)<<i for i,z in enumerate(x));assert bits(w[20:33])==code>>12 and bits(e[20:32])==code%4096;assert w[33:66]==e[32:65] and bits(w[33:66])==pre|((tail>>1)<<18) and (w[66]==0)==(tail&1)
    wr,er=w[67:],e[65:];assert len(wr)==len(er)==33 and [i for i,(x,y) in enumerate(zip(wr,er)) if x!=y]==[b];assert (wr[b]==0)==bool(wz) and (er[b]==0)!=bool(wz) and bits(wr[:b])==flags
    return dict(initial=s,fork=deck,mask=code,early=flags,wswitch=wz,heads=[wr,er])

def lemma(rt):
    w,e=rt;assert all((e[i]==e[j])==(w[i]==w[j]) for i in range(33) for j in range(33));fixed=[i for i,(a,g) in enumerate(zip(A,G)) if a==g];assert fixed==[15] and G[15]==52;assert inv(G)[0]==41 and set(inv(A)[1:37])==set(range(47,83));report=[]
    for b in range(33):
        shared=sorted(set(e[:b])&set(e[b+1:]));reason='common seven-cell prefix' if b>=7 else 'repeated exceptional pair' if e[b] in e[:b]+e[b+1:] else 'too many unchanged partners' if len(shared)>len(fixed) else None
        report.append(dict(offset=b,pair=[e[b],w[b]],spanning=shared,reason=reason))
    assert [r['offset'] for r in report if not r['reason']]==[0,1,2];return report

def main():
    sets=list(datasets());proof=lemma(sets[2][5]);lemma(sets[3][5]);res=dict(hashes={str(f.relative_to(D.parents[1])):H(f.read_bytes()) for f in [FILE,D/'SWITCH_PLAN.md',Path(__file__),*(PR/f for f in ['run.py','grid.cpp','boundary.py','independent.cpp','bridge.cpp','seam.hpp','boundary.json'])]},lemma=proof,cases=[])
    with tempfile.TemporaryDirectory(dir=Path(os.environ['LOCALAPPDATA'])/'Temp/opencode') as tmp:
        t=Path(tmp);res['sources']=sources(t);cmd=lambda exe,*args:subprocess.check_output(['docker','run','--rm','--cpus=12','-e','OMP_STACKSIZE=32M','--mount',f'type=bind,source={tmp},target=/w','-w','/w','--entrypoint',exe,IMG,*map(str,args)],text=True,timeout=180);cmd('g++','-std=c++17','-O3','-fopenmp','s.cpp','-o','scan');physical=False
        for b in range(3):
            for flags in range(1<<b):
                for wz in (0,1):
                    phase={'b':b,'flags':flags,'wzero':wz,'out':{}};res['cases'].append(phase)
                    for name,op,rs,lf,ins,rt,ids,truth in sets:
                        if truth:rt=plant(rs,lf,ins,rt,truth[-1],b,flags,wz);replay(truth[-1],op,rs,lf,ins,rt,truth[0],(truth[1]|truth[3]<<17)%2**18,(((truth[1]|truth[3]<<17)>>18)<<1)|truth[2],b,flags,wz)
                        data=' '.join(map(str,op+sum(rs,[])+sum(lf,[])+[ins]+sum(rt,[])));(t/'data').write_text(data);(t/'physicalKeys').write_text('');before=time.monotonic();nw,ne,lib=map(int,cmd('/w/scan',120,b,truth[0] if truth else -1,flags,wz).split());blob=(t/'gridStatus').read_bytes();rows=[list(map(int,l.split())) for l in blob.splitlines()];assert len(rows)==nw;tot=[sum(r[i] for r in rows) for i in range(1,9)];skip=nw*ne-tot[0];hits=[]
                        for line in (t/'physicalKeys').read_text().splitlines():
                            code,pre,tail,*deck=map(int,line.split());hits.append(replay(deck,op,rs,lf,ins,rt,code,pre,tail,b,flags,wz))
                        status='SAT' if hits else 'NO' if not skip and tot[-2:]==[0,0] else 'UNKNOWN';assert len(hits)==tot[-1];item=dict(status=status,arms=[nw,ne],library=lib,totals=tot,skipped=skip,input_sha=H(data.encode()),status_sha=H(blob),witnesses=hits,seconds=round(time.monotonic()-before,2));phase['out'][name]=item;(D/f'switch_{b}_{flags}_{wz}_{name}.gz').write_bytes(gzip.compress(blob,mtime=0));(D/'switch.json').write_text(json.dumps(res,indent=1));print(name,b,flags,wz,status,item['seconds'],flush=True)
                        if truth and not hits:raise RuntimeError('Positive control gate failed')
                        if not truth and hits:physical=True
                    if physical:return

if __name__=='__main__':main()
