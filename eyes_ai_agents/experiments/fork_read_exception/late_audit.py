import array,gzip,importlib.util,json,os,random,subprocess,sys,tempfile,time
from pathlib import Path
D=Path(__file__).resolve().parent;PR=D.parent/'fork_reverse_join';sys.path.insert(0,str(PR));from run import H,IMG,I,A,G,decode,enc,inv
sp=importlib.util.spec_from_file_location('repair',D/'run.py');rr=importlib.util.module_from_spec(sp);sp.loader.exec_module(rr);rep=rr.sub

def main():
    files=[D/'LATE_AUDIT_PLAN.md',D/'run.py',Path(__file__),PR/'bridge.cpp',PR/'seam.hpp',D.parent/'fork_bridge_census/candidate_masks.u32.gz'];allm=array.array('I',gzip.decompress(files[-1].read_bytes()));assert len(allm)==82084 and H(allm.tobytes())=='a7cd5d0d211a04eeda269303f3d6873ec3913b5a7a7d1675f0b2a78d6cecc00a';res={'hashes':{str(f.relative_to(D.parents[1])):H(f.read_bytes()) for f in files},'cases':{}}
    with tempfile.TemporaryDirectory(dir=Path(os.environ['LOCALAPPDATA'])/'Temp/opencode') as tmp:
        t=Path(tmp);s=(PR/'seam.hpp').read_text();s=rep(s,'edge(g,rgt[1][t],83+rgt[0][t],U[z]);','if(t>=7)edge(g,rgt[1][t],83+rgt[0][t],U[z]);');s=rep(s,'for(int i=32;i>=0;i--)a=backward(a,rgt[x<N?1:0][i],x%N);','for(int i=32;i>=0;i--){if(x>=N&&i<7)a=img(A,a)|img(G,a);else a=backward(a,rgt[x<N?1:0][i],x%N);}');(t/'seam.hpp').write_text(s)
        s=(PR/'bridge.cpp').read_text();s=rep(s,'for(auto&r:rgt)for(auto&v:r)in>>v;', 'for(int i=7;i<33;i++)in>>rgt[0][i];for(auto&v:rgt[1])in>>v;');s=rep(s,'for(int c:rgt[i])used[c]=true;', 'for(int j=i?0:7;j<33;j++)used[rgt[i][j]]=true;');s=rep(s,'for(int i=0;i<33;i++)rightEdges.emplace_back', 'for(int i=7;i<33;i++)rightEdges.emplace_back');s=rep(s,'any_of(rgt[0],rgt[0]+33','any_of(rgt[0]+7,rgt[0]+33');(t/'s.cpp').write_text(s);res['generated']={n:H((t/n).read_bytes()) for n in ('seam.hpp','s.cpp')};cmd=lambda exe,*args:subprocess.check_output(['docker','run','--rm','--cpus=12','-e','OMP_STACKSIZE=32M','--mount',f'type=bind,source={tmp},target=/w','-w','/w','--entrypoint',exe,IMG,*map(str,args)],text=True,timeout=260);cmd('g++','-O3','-std=c++17','-fopenmp','s.cpp','-o','chk')
        for name,op,rs,lf,ins,rt,truth in rr.make():
            masks=list(allm);random.Random(118933).shuffle(masks)
            if truth:masks=sorted(set(masks[:3275])|{truth[0]});random.Random(118933).shuffle(masks)
            src=' '.join(map(str,op+sum(rs,[])+sum(lf,[])+[ins]+rt[0][7:]+rt[1]));(t/'data').write_text(src);(t/'masks').write_bytes(array.array('I',masks).tobytes());start=time.monotonic();cmd('/w/chk',180,0);blob=(t/'status').read_bytes();rows=[list(map(int,l.split())) for l in blob.splitlines()];assert [r[0] for r in rows]==masks;st=[sum(x[1]==i for x in rows) for i in range(4)];hits=[]
            for l in (t/'hits').read_text().splitlines():
                code,pre,z,tail,*deck=map(int,l.split());flags=pre|tail<<17;hits.append(rr.replay(deck,op,rs,lf,ins,rt,(1<<33)-128,-1,code,flags%2**18,((flags>>18)<<1)|z,False))
            assert len(hits)==st[1] and (not truth or hits);rec=dict(status=st,witnesses=hits,seconds=round(time.monotonic()-start,2),input_sha=H(src.encode()),mask_sha=H((t/'masks').read_bytes()),sha=H(blob));(D/f'late_check_{name}.gz').write_bytes(gzip.compress(blob,mtime=0));res['cases'][name]=rec;(D/'late_check.json').write_text(json.dumps(res,indent=1));print(name,st,rec['seconds'],flush=True)

if __name__=='__main__':main()
