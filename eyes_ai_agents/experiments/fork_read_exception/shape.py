import array,gzip,importlib.util,json,os,random,subprocess,sys,tempfile,time
from pathlib import Path

D=Path(__file__).resolve().parent;ROOT=D.parents[1];PH=D.parent/'fork_physical';B=D.parent/'fork_bridge_census';PR=D.parent/'fork_reverse_join';sys.path.insert(0,str(PR));from run import A,G,I,H,IMG,inv,enc,decode,datasets,FILE
sp=importlib.util.spec_from_file_location('arm_census',B/'run.py');cm=importlib.util.module_from_spec(sp);sp.loader.exec_module(cm)

def one(s,a,b):assert s.count(a)==1,a;return s.replace(a,b)

def native_source():
    s=(PH/'solve.cpp').read_text();inc=(PH/'opening.inc').read_text();jb=(PH/'joint.inc').read_text();jb=one(jb,'int forced=w==c?', '''if(t>=34){bool readW=z?(w==c)==(i==0):(w!=c||(i>0&&i<37));bool readE=z?(e==c)==(j==0):(e!=c||(j>0&&j<37));if(readW&&readE&&prev[z?gi[i]:ai[i]][z?gi[j]:ai[j]])ok=true;continue;}
 int forced=w==c?''');inc=one(inc,'struct Both: Search {',jb+'\nstruct Both: Search {');inc=one(inc,'for(int c:opening)if(group[c]<0)','vector<int> extra(opening,opening+20);extra.insert(extra.end(),observed,observed+33);for(int c:extra)if(group[c]<0)');inc=one(inc,'for(int c=0;c<N;c++)if(group[c]>=0 && !narrow(start,c,preSlots[c]))return false;', '''P iw,ie;for(int j=0;j<N;j++){iw[fw[j]]=j;ie[fe[j]]=j;}for(int c=0;c<N;c++)if(group[c]>=0){M keep=0;for(M a=preSlots[c];a;a&=a-1){int p=low(a);if(posOK[c][iw[p]][ie[p]])keep|=bit(p);}if(!narrow(start,c,keep))return false;}''');inc=one(inc,'if((t<67&&!forward.size)', '''Options sw{};int cw=0;if(t>=34&&t<67){cw=observed[t-34];sw=options(cw,w,d,false);for(int z=0;z<2;z++){if(!sw.choices[z])forward.choices[z]=0;if(group[cw]==group[cf])forward.choices[z]&=sw.choices[z];}forward.size=pop(forward.choices[0]|forward.choices[1]);}
 if((t<67&&!forward.size)''');inc=one(inc,'else if(run(t+1,r,move(f,u),w,rev,next))return true;', 'else{next[group[cw]]&=sw.choices[z];if(next[group[cw]]&&run(t+1,r,move(f,u),move(w,u),rev,next))return true;}');s=one(s,'int main(int argc',inc+'\nint main(int argc');s=one(s,'ifstream in("input");','prepareOpening();ifstream in("input");');s=one(s,'if(!in)return 3;','if(!in)return 3;initJoint();');s=one(s,'Search s{}','Both s{}');s=one(s,'s.dfs(0,s.fe,s.fw,s.start)','s.run(0,0,s.fe,s.fw,I,s.start)');s=one(s,'if(pick<0){deck.fill(83);','if(pick<0){M seen=0;for(int g=0;g<n;g++){M m=footprint[g][low(d[g])];if(seen&m)return false;seen|=m;}deck.fill(83);');s=one(s,'#pragma omp parallel for schedule(dynamic,8)','std::atomic<bool> found{false};\n    #pragma omp parallel for schedule(dynamic,8)');s=one(s,'if(chrono::duration','if(found.load()||chrono::duration');return one(s,'if(ok&&!probe){','if(ok&&!probe){found.store(true);')

def data():
    for idx,(name,op,rs,lf,ins,rt,ids,truth) in enumerate(datasets()):
        if truth:
            deck=truth[-1];p=decode(inv(deck),rs[0]+lf[0]+[ins])[1];e=decode(inv(deck),rs[1]+lf[1])[1];er=decode(e,rt[1])[0];r=random.Random(118975+idx);wh=[r.randrange(1,37) if v else 0 for v in er];rt=[enc(inv(p),wh),rt[1]]
        yield name,op,rs,lf,ins,rt,truth

def replay(deck,op,rs,lf,ins,rt,m):
    di=deck[:]
    for c in reversed(op):
        x=di.index(c);assert x==41 or x>=47;di=[di[i] for i in inv(G if x==41 else A)]
    assert decode(inv(di),op)[1]==inv(deck);w,_=decode(inv(di),op+rs[0]+lf[0]+[ins]+rt[0]);e,_=decode(inv(di),op+rs[1]+lf[1]+rt[1]);bits=lambda v:sum((h==0)<<i for i,h in enumerate(v));assert bits(w[20:33])==m>>12 and bits(e[20:32])==m%4096 and w[33:66]==e[32:65] and bits(w[67:])==bits(e[65:]);wr,er=w[67:],e[65:];return dict(initial=di,fork=deck,mask=m,heads=[wr,er],differences=[i for i,(x,y) in enumerate(zip(wr,er)) if x!=y])

def main():
    prior=json.loads((PH/'result.json').read_bytes());old=json.loads((PH/'opening_result.json').read_bytes());res=dict(hashes={str(p.relative_to(ROOT)):H(p.read_bytes()) for p in [D/'SHAPE_PLAN.md',Path(__file__),PH/'solve.cpp',PH/'opening.inc',PH/'joint.inc',PH/'result.json',PH/'opening_result.json',PR/'run.py',B/'transport.cpp',B/'run.py',FILE]},cases={});src=native_source();res['compiled_sha']=H(src.encode());
    with tempfile.TemporaryDirectory(dir=Path(os.environ['LOCALAPPDATA'])/'Temp/opencode') as tmp:
        t=Path(tmp);cmd=lambda exe,*args:subprocess.check_output(['docker','run','--rm','--cpus=12','-e','OMP_STACKSIZE=32M','--mount',f'type=bind,source={tmp},target=/w','-w','/w','--entrypoint',exe,IMG,*map(str,args)],text=True,timeout=260)
        for source,exe in [(src,'scan'),((B/'transport.cpp').read_text(),'prepare')]:
            (t/'s.cpp').write_text(source);cmd('g++','-O3','-std=c++17','-fopenmp','s.cpp','-o',exe)
        for name,op,rs,lf,ins,rt,truth in data():
            rec={};res['cases'][name]=rec
            if truth:
                parts=[]
                for r,l in zip(rs,lf):
                    masks=cm.census(r);parts.extend([len(r),*r,l[0],len(masks),*masks]);
                parts.extend(v for edge in zip(lf[1],lf[0]) for v in edge);(t/'in').write_text(' '.join(map(str,parts)));cmd('/w/prepare');blob=(t/'pairs').read_bytes();replay(truth[-1],op,rs,lf,ins,rt,truth[0])
            else:blob=gzip.decompress((B/'candidate_masks.u32.gz').read_bytes());
            source=' '.join(map(str,sum(rs,[])+sum(lf,[])+[ins]+rt[1]));assert H(source.encode())==prior['cases'][name]['input_sha'];assert op==old['cases'][name]['opening'];(t/'input').write_text(source);(t/'opening').write_text(' '.join(map(str,op)));(t/'reveal').write_text(' '.join(map(str,[33,*rt[0]])));rec['input_sha']=H((t/'input').read_bytes()+(t/'opening').read_bytes()+(t/'reveal').read_bytes())
            phases=prior['cases'][name]['phases']|old['cases'][name]['phases'];q={x:1 for x in array.array('I',blob)}
            for label in ('prefix8','left','right','right_deep','opening','opening_deep'):
                deep=label.endswith('_deep');g=sorted(m for m,v in q.items() if v>=(2 if deep else 1));random.Random(118895).shuffle(g);st=gzip.decompress((PH/f'{name}_{label}.z').read_bytes());assert H(st)==phases[label]['status_sha'] and H(array.array('I',g).tobytes())==phases[label]['group_hash'];qq=dict(zip(g,st));q.update(qq) if deep else None
                if not deep:q=qq
            gg=[m for m,v in q.items() if v];assert not truth or truth[0] in gg;rec['starting_masks']=len(gg);frozen=old['cases'][name]['witnesses']['opening'];valid=0
            for h in frozen.values():
                try:replay(h['fork'],op,rs,lf,ins,rt,h['tape']);valid+=1
                except AssertionError:pass
            rec['frozen_keys_tested']=len(frozen);rec['frozen_keys_fit']=valid;rec['phases']=[]
            for cap in (8192,65536):
                gg.sort();random.Random(118976).shuffle(gg);(t/'masks').write_bytes(array.array('I',gg).tobytes());before=time.monotonic();stat=list(map(int,cmd('/w/scan',67,cap,180,12,0,-1).split()));st=(t/'status').read_bytes();assert len(st)==len(gg) and stat[:4]==[st.count(i) for i in range(4)];out=dict(zip(gg,st));assert not truth or out.get(truth[0],3)!=0;keys=[]
                for line in (t/'hits').read_text().splitlines():
                    m,*kd=map(int,line.split());assert out[m]==1;keys.append(replay(kd,op,rs,lf,ins,rt,m))
                assert len(keys)==stat[1];rec['phases'].append(dict(cap=cap,stats=stat,seconds=round(time.monotonic()-before,2),status_sha=H(st),group_sha=H((t/'masks').read_bytes()),keys=keys));(D/f'shape_{name}_{cap}.gz').write_bytes(gzip.compress(st,mtime=0));(D/'shape.json').write_text(json.dumps(res,indent=1));print(name,cap,stat,'distances',[len(k['differences']) for k in keys],flush=True)
                if keys:break
                gg=[m for m,v in out.items() if v>=2];
                if not gg:break
            if truth and not any(x['keys'] for x in rec['phases']):raise RuntimeError('shape recovery gate closed')

if __name__=='__main__':main()
