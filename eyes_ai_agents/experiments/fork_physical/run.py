import array, collections, gzip, hashlib, json, os, random, subprocess, sys, tempfile, time
from pathlib import Path

D=Path(__file__).resolve().parent; B=D.parent/'fork_bridge_census'
sys.path.insert(0,str(B));from run import A,G,census,emit,FILE
H=lambda b:hashlib.sha256(b).hexdigest(); IMG='sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06'

def unpack(b):
    a=array.array('I');a.frombytes(b);return a

def decode(deck,row):
    out=[]
    for c in row:
        h=deck.index(c);assert h<37;out.append(h);deck=[deck[i] for i in (A if h else G)]
    return deck,out

def cases():
    raw=FILE.read_bytes();p=json.loads(raw)['full'];assert sum(map(len,p.values()))==1036
    rows=[p['W4'][21:34],p['E5'][21:33]];left=[p['W4'][34:67],p['E5'][33:66]];ins=p['W4'][67];post=p['E5'][66:99];r=random.Random(118890);rho=r.sample(range(83),83);r2=random.Random(118891);r3=random.Random(118893)
    for i in range(2):
        deck=r.sample(range(83),83);hs=[[0 if r.random()<.2 else r.randrange(1,37) for _ in row] for row in rows];sh=[0 if r2.random()<.2 else r2.randrange(1,37) for _ in range(33)];j=0 if i else 19;rh=[0 if r3.random()<.2 else r3.randrange(1,37) for _ in range(33)];ws=emit(deck,hs[0]+sh+[j]+rh);es=emit(deck,hs[1]+sh+rh);m=[sum((h==0)<<j for j,h in enumerate(v)) for v in hs];yield f'plant{i}',[ws[:13],es[:12]],[ws[13:46],es[12:45]],ws[46],es[45:],(m[0]<<12)|m[1],deck
    yield 'Eyes',rows,left,ins,post,None,None
    yield 'rename',[[rho[c] for c in row] for row in rows],[[rho[c] for c in row] for row in left],rho[ins],[rho[c] for c in post],None,None

def replay(deck,rows,left,ins,post,code,full):
    frames=[]
    for row,mask in zip(rows,[code>>12,code&4095]):
        d,hs=decode(deck,row);assert sum((h==0)<<i for i,h in enumerate(hs))==mask;frames.append(d)
    w,x=decode(frames[0],left[0]);e,y=decode(frames[1],left[1]);assert x==y
    if full:
        w,j=decode(w,[ins]);_,h=decode(e,post);return emit(w,h)[0]

def main():
    old=json.loads((B/'transport.json').read_text());res={'hashes':{p.name:H(p.read_bytes()) for p in [D/'solve.cpp',Path(__file__),D/'PLAN.md',FILE,B/'transport.json',B/'transport.cpp']},'cases':{}}
    with tempfile.TemporaryDirectory(dir=Path(os.environ['LOCALAPPDATA'])/'Temp/opencode') as temp:
        t=Path(temp)
        def native(exe,*args,timeout=300):return subprocess.check_output(['docker','run','--rm','--cpus=12','--mount',f'type=bind,source={temp},target=/w','-w','/w','--entrypoint',exe,IMG,*map(str,args)],text=True,timeout=timeout)
        for src,exe in ((B/'transport.cpp','prepare'),(D/'solve.cpp','solve')):
            (t/'s.cpp').write_bytes(src.read_bytes());native('g++','-std=c++17','-O3','-fopenmp','s.cpp','-o',exe)
        for name,rows,left,ins,post,truth,deck in cases():
            if truth is None:b=gzip.decompress((B/'candidate_masks.u32.gz').read_bytes())
            else:
                parts=[]
                for row,lf in zip(rows,left):
                    masks=census(row);parts.extend([len(row),*row,lf[0],len(masks),*masks]);
                parts.extend(v for edge in zip(left[1],left[0]) for v in edge);(t/'in').write_text(' '.join(map(str,parts)));native('/w/prepare');b=(t/'pairs').read_bytes();replay(deck,rows,left,ins,post,truth,True)
            assert H(b)==old['cases'][name]['mask_sha'];masks=list(unpack(b));snapshot=' '.join(map(str,sum(rows,[])+sum(left,[])+[ins]+post));(t/'input').write_text(snapshot);rec=dict(input_sha=H(snapshot.encode()),phases={},plant_key=H(bytes(deck)) if deck else None,plant_tape=truth);res['cases'][name]=rec
            def phase(label,group,depth,cap,probe=0,reject=-1,sec=240):
                # Same shuffled recipe order in matched jobs to avoid privileging
                # the first lexicographic slice under a wall clock cap.
                group=sorted(group);random.Random(118895).shuffle(group);(t/'masks').write_bytes(array.array('I',group).tobytes());start=time.monotonic();report=native('/w/solve',depth,cap,sec,12,probe,reject);st=(t/'status').read_bytes();assert len(st)==len(group);rr=list(map(int,report.split()));assert rr[:4]==[st.count(i) for i in range(4)]
                by=dict(zip(group,st));assert truth not in by or by[truth]!=0;hits=[]
                for line in (t/'hits').read_text().splitlines():
                    code,*d=map(int,line.split());assert by[code]==1 and sorted(d)==list(range(83));v=replay(d,rows,left,ins,post,code,depth==67);assert reject<0 or reject==v;hits.append((code,d,v))
                assert probe or len(hits)==rr[1];(D/f'{name}_{label}.z').write_bytes(gzip.compress(bytes(st),mtime=0));rec['phases'][label]=dict(report=rr,elapsed=round(time.monotonic()-start,2),status_sha=H(st),group_hash=H((t/'masks').read_bytes()),plant_status=by.get(truth),first_labels=sorted({x[2] for x in hits if x[2]!=None}),example=hits[0] if hits else None);print(name,label,rr,rec['phases'][label]['first_labels'],flush=True);(D/'result.json').write_text(json.dumps(res,indent=1));return by
            p=phase('prefix8',masks,8,10**12,1);surv=[k for k,v in p.items() if v];q=phase('left',surv,33,4096);live=[k for k,v in q.items() if v];r=phase('right',live,67,4096) if live else {}
            todo=[k for k,v in r.items() if v>=2];
            if todo and (1 in q.values() or 1 in r.values()):phase('right_deep',todo,67,65536)

if __name__=='__main__':main()
