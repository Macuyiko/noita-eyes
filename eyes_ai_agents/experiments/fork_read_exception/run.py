"""Full-grid physical read-exception test. Reuse the pinned N1187 join;
all changes to its compiled source are explicit and validated replacements.
"""
import gzip,json,os,subprocess,sys,tempfile,time
from pathlib import Path

D=Path(__file__).resolve().parent
PR=D.parent/'fork_reverse_join';sys.path.insert(0,str(PR))
import boundary as old
from boundary import A,G,H,IMG,I,FILE,decode,enc,inv,datasets


def sub(text, before, after):
    assert text.count(before)==1, before
    return text.replace(before,after)


def build(t):
    old.sources(t);p=t/'s.cpp';s=p.read_text()
    # The input file contains only the W right cells actually supplied.
    s=sub(s,'int useOpening=1;reveal=atoi(argv[2]);','int useOpening=atoi(argv[2]);int bad=atoi(argv[4]);unsigned long long mask=stoull(argv[5]);reveal=33;phys::bad=bad;')
    s=sub(s,'for(int i=0;i<reveal;i++)rd(rights[0][i]);','for(int i=0;i<33;i++){rights[0][i]=-1;if((mask>>i)&1)rd(rights[0][i]);} if(bad>=0){phys::differentW=rights[0][bad];if(phys::differentW<0)abort();}')
    s=sub(s,'if(i<reveal)newp[rights[1][i]]=rights[0][i];','if(rights[0][i]>=0 && i!=bad){int &y=newp[rights[1][i]];if(y>=0 && y!=rights[0][i])abort();y=rights[0][i];}')
    s=sub(s,'v=back(v,rights[side][i],c);','v=rights[side][i]<0 ? convert(v,perm[0])|convert(v,perm[1]) : back(v,rights[side][i],c);')
    # Do not use equality/ordinary information at the exception in the
    # join. The final fitter checks both actual reads exactly.
    s=sub(s,'phys::I=zeroId;','phys::forkOnly=!useOpening;phys::I=zeroId;');p.write_text(s)
    p=t/'independent.cpp';s=p.read_text();s=sub(s,'phys::Fit fit;if(!fit.c.init', 'phys::Fit fit;fit.relative=rel;if(!fit.c.init');s=sub(s,'fit.finish(0,0,zeroId,e,dom)','fit.finish(phys::forkOnly?20:0,0,zeroId,e,dom)');p.write_text(s)
    p=t/'bridge.cpp';s=p.read_text();s=sub(s,'struct Fit{','int bad=-1,differentW=-1;bool forkOnly=false;\nstruct Fit{ P relative;');s=sub(s,'if(k<0){fork.fill(83);','if(k<0){if(bad>=0){int x=rgt[1][bad],y=differentW;int px=c.pos[x][low(d[c.group[x]])],py=c.pos[y][low(d[c.group[y]])];if(relative[px]==py)return false;}fork.fill(83);');s=sub(s,'if(o==20&&t==33)return pack(d);','if(bad>=0 && t==bad){if(!c.narrow(d,differentW,img(mul(relative,right),ORD)))return false;}if(o==20&&t==33)return pack(d);');s=sub(s,'int n=bool(b0)+bool(b1);','if(side && t==bad)b1=0;int n=bool(b0)+bool(b1);');p.write_text(s)
    return {fn:H((t/fn).read_bytes()) for fn in ('bridge.cpp','seam.hpp','independent.cpp','s.cpp')}


def make():
    for name,op,rs,ls,ins,rt,_,truth in datasets():
        if truth:
            code,_,_,_,deck=truth;wp=decode(inv(deck),rs[0]+ls[0]+[ins])[1];ep=decode(inv(deck),rs[1]+ls[1])[1];rh=decode(ep,rt[1])[0];rh[6]=rh[6] or 7;et=enc(inv(ep),rh);ordinary=enc(inv(wp),rh);before=decode(wp,ordinary[:6])[1];candidates=[i for i in range(1,37) if i!=rh[6]]
            # Prefer a site that spoils the unmodified right bijection (not
            # one whose differing read can be hidden by a static relabel).
            candidates.sort(key=lambda i:not any(j!=6 and y==before.index(i) and et[j]!=et[6] for j,y in enumerate(ordinary)));hw=rh[:];hw[6]=candidates[0];wt=enc(inv(wp),hw);assert wt[:6]+wt[7:]==ordinary[:6]+ordinary[7:] and wt[6]!=ordinary[6];rt=[wt,et]
        yield name,op,rs,ls,ins,rt,truth


def replay(deck,op,rs,ls,ins,rt,mask,bad,code,pre,tail,fork_only):
    s=deck[:]
    if not fork_only:
        for c in op[::-1]:
            j=s.index(c);assert j==41 or j>=47;s=[s[k] for k in inv(G if j==41 else A)]
        assert decode(inv(s),op)[1]==inv(deck)
    w,wp=decode(inv(deck),rs[0]+ls[0]+[ins]);e,ep=decode(inv(deck),rs[1]+ls[1]);assert w[13:46]==e[12:];bits=lambda hs:sum((h==0)<<i for i,h in enumerate(hs));assert (bits(w[:13])<<12)|bits(e[:12])==code;flags=pre|((tail>>1)<<18);assert bits(e[12:])==flags and (tail&1)==(w[-1]==0)
    er,_=decode(ep,rt[1]);wr=er[:];out=[]
    for i,eh in enumerate(er):
        if i==bad:wr[i]=wp[rt[0][i]];assert 0<wr[i]<37 and 0<eh<37 and wr[i]!=eh
        wh=wr[i];val=wp.index(wh);out.append(val)
        if mask>>i&1:assert val==rt[0][i]
        wp=[inv(G if wh==0 else A)[p] for p in wp]
    return dict(initial=None if fork_only else s,fork=deck,private=code,flags=flags,insert_mode=tail&1,heads=[wr,er],W_completion=out)


def query(t,native,data,mask,bad,use,sec,tag):
    name,op,rs,ls,ins,rt,truth=data;ss=' '.join(map(str,op+sum(rs,[])+sum(ls,[])+[ins]+[x for i,x in enumerate(rt[0]) if mask>>i&1]+rt[1]));(t/'data').write_text(ss);(t/'physicalKeys').write_text('');tm=time.monotonic();nw,ne,lib=map(int,native('/w/scan',sec,use,truth[0] if truth else -1,bad,mask).split());blob=(t/'gridStatus').read_bytes();rows=[list(map(int,l.split())) for l in blob.splitlines()];assert len(rows)==nw;tot=[sum(r[i] for r in rows) for i in range(1,9)];keys=[]
    for line in (t/'physicalKeys').read_text().splitlines():
        code,flags,tail,*deck=map(int,line.split());keys.append(replay(deck,op,rs,ls,ins,rt,mask,bad,code,flags,tail,not use))
    assert len(keys)==tot[-1];skipped=nw*ne-tot[0];status='SAT' if keys else 'NO' if skipped==0 and tot[-2]==0 else 'UNKNOWN';rec=dict(status=status,mask=mask,bad=bad,opening=use,arms=[nw,ne],library=lib,totals=tot,skipped=skipped,keys=keys,input_sha=H(ss.encode()),status_sha=H(blob),seconds=round(time.monotonic()-tm,2));(D/f'{tag}_{name}.gz').write_bytes(gzip.compress(blob,mtime=0));print(tag,name,status,rec['seconds'],tot,flush=True);return rec


def main():
    allsets=list(make());res=dict(hashes={str(f.relative_to(D.parents[1])):H(f.read_bytes()) for f in [FILE,D/'PLAN.md',Path(__file__),*(PR/f for f in ['run.py','grid.cpp','boundary.py','independent.cpp','bridge.cpp','seam.hpp'])]},cases={});
    with tempfile.TemporaryDirectory(dir=Path(os.environ['LOCALAPPDATA'])/'Temp/opencode') as tmp:
        t=Path(tmp);res['native_sources']=build(t);native=lambda exe,*args:subprocess.check_output(['docker','run','--rm','--cpus=12','-e','OMP_STACKSIZE=32M','--mount',f'type=bind,source={tmp},target=/w','-w','/w','--entrypoint',exe,old.IMG,*map(str,args)],text=True,timeout=240);native('g++','-std=c++17','-O3','-fopenmp','s.cpp','-o','scan');allmask=2**33-1
        for tag,mask,bad in [('one',allmask,6),('late',allmask^127,-1)]:
            if tag=='late' and res['cases']['one']['Eyes']['status']!='NO':break
            stage={};res['cases'][tag]=stage
            for data in allsets:
                name=data[0];stage[name]=query(t,native,data,mask,bad,1,180,tag);(D/'result.json').write_text(json.dumps(res,indent=1));
                if data[-1] and stage[name]['status']!='SAT':raise RuntimeError('Failed repair plant gate')

if __name__=='__main__':main()
