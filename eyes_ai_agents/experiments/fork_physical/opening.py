import os,sys,importlib.util
from pathlib import Path
_spec=importlib.util.spec_from_file_location('physical',Path(__file__).with_name('run.py'));_mod=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(_mod)
globals().update({k:v for k,v in vars(_mod).items() if not k.startswith('_')})


def invert_prefix(fork,opening):
    d=fork[:];ai=[A.index(k) for k in range(83)];gi=[G.index(k) for k in range(83)];hs=[]
    for c in reversed(opening):
        p=d.index(c);assert p==41 or 47<=p<83;h=0 if p==41 else A[p];hs.append(h);d=[d[k] for k in (gi if p==41 else ai)]
    assert emit(d,hs[::-1])==opening and decode(d,opening)[0]==fork;return d


def main():
    base=json.loads((D/'result.json').read_bytes());out=dict(hashes={p.name:H(p.read_bytes()) for p in [D/'result.json',D/'opening.inc',D/'OPENING_PLAN.md',Path(__file__),D/'solve.cpp',FILE]},cases={});p=json.loads(FILE.read_bytes())['full'];rng=random.Random(118890);rho=rng.sample(range(83),83);held={};root_rng=random.Random(118897)
    with tempfile.TemporaryDirectory(dir=Path(os.environ['LOCALAPPDATA'])/'Temp/opencode') as tmp:
        t=Path(tmp)
        def cmd(exe,*args):return subprocess.check_output(['docker','run','--rm','--cpus=12','--mount',f'type=bind,source={tmp},target=/w','-w','/w','--entrypoint',exe,IMG,*map(str,args)],text=True,timeout=315)
        code=(D/'solve.cpp').read_text();new=code.replace('int main(int argc', (D/'opening.inc').read_text()+'\nint main(int argc').replace('ifstream in("input");','prepareOpening();ifstream in("input");').replace('Search s{}','Both s{}').replace('s.dfs(0,s.fe,s.fw,s.start)','s.run(0,0,s.fe,s.fw,I,s.start)');assert new!=code
        for src,exe in [(code,'base'),(new,'both'),((B/'transport.cpp').read_text(),'prepare')]:
            (t/'s.cpp').write_text(src);cmd('g++','-std=c++17','-fopenmp','-O3','s.cpp','-o',exe)
        for name,rs,ls,ins,post,truth,deck in cases():
            old=base['cases'][name];key_for={};rec=dict(phases={},witnesses={});out['cases'][name]=rec
            if truth is not None:
                parts=[]
                for r,l in zip(rs,ls):
                    masks=census(r);parts.extend([len(r),*r,l[0],len(masks),*masks]);
                parts.extend(v for edge in zip(ls[1],ls[0]) for v in edge);(t/'in').write_text(' '.join(map(str,parts)));cmd('/w/prepare');b=(t/'pairs').read_bytes();op=[];d=deck[:]
                for _ in range(20):
                    s=root_rng.choice([41,*range(47,83)]);op.append(d[s]);u=G if s==41 else A;d=[d[u.index(i)] for i in range(83)]
                op.reverse();assert invert_prefix(deck,op)==d;held[name]=replay(deck,rs,ls,ins,post,truth,True)
            else:
                b=gzip.decompress((B/'candidate_masks.u32.gz').read_bytes());op=p['W4'][1:21];assert op==p['E5'][1:21];op=[rho[c] for c in op] if name=='rename' else op
            allm=list(unpack(b));(t/'input').write_text(' '.join(map(str,sum(rs,[])+sum(ls,[])+[ins]+post)));assert H((t/'input').read_bytes())==old['input_sha'];(t/'opening').write_text(' '.join(map(str,op)));rec['opening']=op
            def order(group):
                g=sorted(group);random.Random(118895).shuffle(g);return g
            def statuses(label,group):
                group=order(group);assert H(array.array('I',group).tobytes())==old['phases'][label]['group_hash'];st=gzip.decompress((D/f'{name}_{label}.z').read_bytes());assert H(st)==old['phases'][label]['status_sha'];return dict(zip(group,st))
            pf=statuses('prefix8',allm);lf=statuses('left',[k for k,v in pf.items() if v]);rt=statuses('right',[k for k,v in lf.items() if v]);deep=statuses('right_deep',[k for k,v in rt.items() if v>=2]);rt.update(deep);live=[k for k,v in rt.items() if v];assert not truth or truth in live
            def phase(label,group,cap,base_mode=False):
                group=order(group);(t/'masks').write_bytes(array.array('I',group).tobytes());st=time.monotonic();rr=list(map(int,cmd('/w/base' if base_mode else '/w/both',67,cap,240,12,0,-1).split()));status=(t/'status').read_bytes();assert rr[:4]==[status.count(i) for i in range(4)];by=dict(zip(group,status));assert truth not in by or by[truth]!=0;keys={} if base_mode else key_for;n=0
                for ln in (t/'hits').read_text().splitlines():
                    m,*kd=map(int,ln.split());v=replay(kd,rs,ls,ins,post,m,True);assert by[m]==1 and sorted(kd)==list(range(83));init=invert_prefix(kd,op) if not base_mode else None;keys.setdefault(v,dict(tape=m,fork=kd,initial=init));n+=1
                assert n==rr[1];(D/f'{name}_{label}.z').write_bytes(gzip.compress(status,mtime=0));rec['phases'][label]=dict(report=rr,seconds=round(time.monotonic()-st,2),status_sha=H(status),group_hash=H((t/'masks').read_bytes()),plant_status=by.get(truth));rec['witnesses']['fork_only' if base_mode else 'opening']=keys;print(name,label,rr,'forecast labels',len(keys),flush=True);(D/'opening_result.json').write_text(json.dumps(out,separators=(',',':')));return by
            # Re-run only positive IDs to recover representative fork certificates.
            phase('save_fork',live,65536,True);by=phase('opening',live,4096);unk=[k for k,v in by.items() if v>=2];
            if unk and (key_for or any(z.get('witnesses',{}).get('opening') for z in out['cases'].values())):phase('opening_deep',unk,65536)
    frozen=(D/'opening_result.json').read_bytes();held['Eyes']=p['W4'][68];held['rename']=rho[held['Eyes']];scores={name:{k:(v in val) for k,val in out['cases'][name]['witnesses'].items()} for name,v in held.items()};(D/'score.json').write_text(json.dumps(dict(frozen_sha=H(frozen),held=held,in_witnesses=scores),indent=1));print(scores)

if __name__=='__main__':main()
