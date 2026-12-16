from run import *


def sources(t):
    ind=(D/'independent.cpp').read_text();grid=(D/'grid.cpp').read_text();helper='''
int reveal; thread_local unsigned privateCode;
bool complete(Doms allow,const Perm& leftMap,Perm w,Perm e,const Suffix& v, unsigned prefix){
    for(int i=kcut;i<33;i++){int z=(v.code>>(1+i-kcut))&1;B mask=convert(z?1:nonzero,e);allow[lefts[1][i]]&=mask;if(!allow[lefts[1][i]])return false;e=compose(e,perm[z]);w=compose(w,perm[z]);}
    int insmode=v.code&1;allow[ins]&=convert(insmode?1:nonzero,w);if(!allow[ins])return false;auto rel=compose(compose(w,perm[insmode]),inverse(e));
    phys::Graph g;for(int i=0;i<33;i++)phys::edge(g,lefts[1][i],lefts[0][i],leftMap);for(auto [x,y]:late)phys::edge(g,x,y,rel);
    array<B,166> a;a.fill(whole);copy(allow.begin(),allow.end(),a.begin());phys::Fit fit;if(!fit.c.init(g,a,active))return false;auto dom=fit.c.starts;bool sat=fit.finish(0,0,zeroId,e,dom);
    if(sat){
    #pragma omp critical(boundarykey)
    {ofstream file("physicalKeys",ios::app);file<<privateCode<<' '<<prefix<<' '<<v.code;for(int x:fit.fork)file<<' '<<x;file<<'\\n';}}
    return sat;
}
'''
    ind='#include <bits/stdc++.h>\n#include <omp.h>\nnamespace phys {\n#define main unused_physical_main\n#include "bridge.cpp"\n#undef main\n}\n#define main listed_frontier_main\n'+ind.replace('struct Checker{',helper+'\nstruct Checker{').replace('if(consistent(allowed,compose(w,compose(v.change,ie))))','if(consistent(allowed,compose(w,compose(v.change,ie)))&&complete(allowed,l.f,w,e,v,flags))');
    grid=grid.replace('#define main listed_frontier_main\n','').replace('int useOpening=atoi(argv[2]);','int useOpening=1;reveal=atoi(argv[2]);').replace('for(auto&r:rights)for(auto&v:r)rd(v);','for(int i=0;i<reveal;i++)rd(rights[0][i]);for(int i=0;i<33;i++)rd(rights[1][i]);').replace('newp[rights[1][i]]=rights[0][i];','if(i<reveal)newp[rights[1][i]]=rights[0][i];').replace('for(int i=32;i>=0;i--)v=back(v,rights[side][i],c);','for(int i=(side?33:reveal)-1;i>=0;i--)v=back(v,rights[side][i],c);').replace('build_suffix();index_lib();','''phys::I=zeroId;for(int z=0;z<2;z++){phys::U[z]=perm[z];phys::V[z]=undo[z];}for(int i=0;i<20;i++)phys::op[i]=opening[i];for(int i=0;i<33;i++)phys::rgt[1][i]=rights[1][i];build_suffix();index_lib();''').replace('ch.capped=false;','ch.cap=false;').replace('ch.nodes=ch.joins=ch.graphs=0;', 'privateCode=(w.code<<12)|e.code;ch.nodes=ch.joins=ch.graphs=0;').replace('chrono::seconds(atoi(argv[1]));','chrono::seconds(atoi(argv[1]));phys::deadline=endtime;');
    # If the exact physical finisher times out at a relaxed join, never
    # credit the enclosing tape as a completed negative.
    ind=ind.replace('thread_local unsigned privateCode;', 'thread_local unsigned privateCode;thread_local bool physcap=false;').replace('return sat;\n}', 'if(fit.capped)physcap=true;return sat;\n}').replace('hit1=flags;hit2=v.code;return true;}','hit1=flags;hit2=v.code;return true;}if(physcap){cap=true;return false;}');grid=grid.replace('privateCode=(w.code', 'physcap=false;privateCode=(w.code');
    for fn in ['seam.hpp','bridge.cpp']:(t/fn).write_bytes((D/fn).read_bytes())
    (t/'independent.cpp').write_text(ind);(t/'s.cpp').write_text(grid);return H(ind.encode()+grid.encode())


def main():
    sets={x[0]:x for x in datasets()};res=dict(hashes={p.name:H(p.read_bytes()) for p in [D/'BOUNDARY_PLAN.md',Path(__file__),D/'independent.cpp',D/'grid.cpp',D/'seam.hpp',D/'bridge.cpp',D/'run.py',FILE]},steps=[]);lo,hi=4,33;unknown=set()
    with tempfile.TemporaryDirectory(dir=Path(os.environ['LOCALAPPDATA'])/'Temp/opencode') as temp:
        t=Path(temp);res['generated_source_sha']=sources(t);cmd=lambda exe,*args:subprocess.check_output(['docker','run','--rm','--cpus=12','-e','OMP_STACKSIZE=32M','--mount',f'type=bind,source={temp},target=/w','-w','/w','--entrypoint',exe,IMG,*map(str,args)],text=True,timeout=240);cmd('g++','-std=c++17','-O3','-fopenmp','s.cpp','-o','check')
        for step in range(6):
            gaps=sorted({lo,hi,*[x for x in unknown if lo<x<hi]});eligible=[(z-a,-a,(a+z)//2) for a,z in zip(gaps,gaps[1:]) if z-a>1]
            if not eligible:break
            k=max(eligible)[2];rec=dict(k=k,cases={});res['steps'].append(rec)
            for name in ('plant0','plant1','Eyes','rename'):
                _,op,rs,lf,ins,rt,ids,truth=sets[name];data=' '.join(map(str,op+sum(rs,[])+sum(lf,[])+[ins]+rt[0][:k]+rt[1]));(t/'data').write_text(data);(t/'physicalKeys').write_text('');before=time.monotonic();ws,es,lib=map(int,cmd('/w/check',120,k,truth[0] if truth else -1).split());out=(t/'gridStatus').read_bytes();rows=[list(map(int,l.split())) for l in out.splitlines()];tot=[sum(r[i] for r in rows) for i in range(1,9)];sat=[]
                for line in (t/'physicalKeys').read_text().splitlines():
                    code,pr,tail,*deck=map(int,line.split());flags=pr|((tail>>1)<<18);m=tail&1
                    # Reconstruct full right from the independently decoded E5 heads.
                    w=inv(deck);e=inv(deck);_,w=decode(w,rs[0]+lf[0]+[ins]);_,e=decode(e,rs[1]+lf[1]);hh,_=decode(e,rt[1]);guess=enc(inv(w),hh);assert guess[:k]==rt[0][:k];ini=validate(op,rs,lf,ins,[guess,rt[1]],code,flags%2**17,m,flags>>17,deck);sat.append(dict(mask=code,left=flags,mode=m,fork=deck,initial=ini,right=guess,first_mismatch=next((68+j for j,(x,y) in enumerate(zip(guess,rt[0])) if x!=y),None)))
                status='SAT' if sat else 'NO' if tot[0]==ws*es and tot[-2:]==[0,0] else 'UNKNOWN';assert len(sat)==tot[-1] and (not truth or status!='NO');summary=dict(status=status,arms=[ws,es],suffixes=lib,totals=tot,skipped=ws*es-tot[0],witnesses=sat,sha=H(out),input=H(data.encode()),seconds=round(time.monotonic()-before,2));rec['cases'][name]=summary;(D/f'{name}_boundary{k}.gz').write_bytes(gzip.compress(out,mtime=0));print(k,name,status,summary['seconds'],flush=True);(D/'boundary.json').write_text(json.dumps(res,indent=1))
            status=rec['cases']['Eyes']['status'];other=rec['cases']['rename']['status'];assert {status,other}!={'SAT','NO'}
            if status=='SAT':lo=k
            elif status=='NO':hi=k
            else:unknown.add(k)
            res['bracket']=[lo,hi];(D/'boundary.json').write_text(json.dumps(res,indent=1))

if __name__=='__main__':main()
