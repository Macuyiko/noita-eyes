from opening import *


def main():
    saved=json.loads((D/'opening_result.json').read_bytes());base=json.loads((D/'result.json').read_bytes());prior=json.loads((B/'transport.json').read_bytes())['cases'];res={'opening_sha':H((D/'opening_result.json').read_bytes()),'code':H(Path(__file__).read_bytes()),'cases':{}}
    with tempfile.TemporaryDirectory(dir=Path(os.environ['LOCALAPPDATA'])/'Temp/opencode') as temp:
        t=Path(temp)
        def cmd(exe,*args):return subprocess.check_output(['docker','run','--rm','--cpus=12','--mount',f'type=bind,source={temp},target=/w','-w','/w','--entrypoint',exe,IMG,*map(str,args)],text=True,timeout=200)
        inc=(D/'opening.inc').read_text().replace('else if(run(t+1,r,move(f,u),w,rev,next))return true;', '''else if(t==34 && reject>=0){for(int v=z?0:1;v<(z?1:37)&&!capped;v++){auto tmp=next;if(narrow(tmp,c,bit(f[v]))&&narrow(tmp,reject,bit(w[v]))&&run(t+1,r,move(f,u),w,rev,tmp))return true;}}
 else if(run(t+1,r,move(f,u),w,rev,next))return true;''');assert 'tmp,reject' in inc
        code=(D/'solve.cpp').read_text().replace('int main(int argc',inc+'\nint main(int argc').replace('ifstream in("input");','prepareOpening();ifstream in("input");').replace('Search s{}','Both s{}').replace('s.dfs(0,s.fe,s.fw,s.start)','s.run(0,0,s.fe,s.fw,I,s.start)');res['compiled_source_sha']=H(code.encode());
        for src,exe in [(code,'query'),((B/'transport.cpp').read_text(),'prepare')]:
            (t/'s.cpp').write_text(src);cmd('g++','-O3','-std=c++17','-fopenmp','s.cpp','-o',exe)
        for name,rows,left,ins,post,truth,deck in cases():
            old=saved['cases'][name];op=old['opening'];rec=dict(known=sorted(map(int,old['witnesses']['opening'])),queries={},added={});upper=set(range(83))-{ins,dict(zip(left[1],left[0])).get(post[0])};missing=sorted(upper-set(rec['known']));rec['upper']=sorted(upper);res['cases'][name]=rec
            if missing and rec['known']:
                if truth is None:b=gzip.decompress((B/'candidate_masks.u32.gz').read_bytes())
                else:
                    parts=[]
                    for r,l in zip(rows,left):
                        masks=census(r);parts.extend([len(r),*r,l[0],len(masks),*masks]);
                    parts.extend(v for edge in zip(left[1],left[0]) for v in edge);(t/'in').write_text(' '.join(map(str,parts)));cmd('/w/prepare');b=(t/'pairs').read_bytes()
                assert H(b)==prior[name]['mask_sha'];allm=unpack(b)
                def grouped(label,group):
                    group=sorted(group);random.Random(118895).shuffle(group);ph=(base['cases'][name]['phases']|old['phases'])[label];assert H(array.array('I',group).tobytes())==ph['group_hash'];st=gzip.decompress((D/f'{name}_{label}.z').read_bytes());assert H(st)==ph['status_sha'];return dict(zip(group,st))
                def live(st):return [k for k,v in st.items() if v]
                def unk(st):return [k for k,v in st.items() if v>=2]
                rt=grouped('right',live(grouped('left',live(grouped('prefix8',allm)))));rt.update(grouped('right_deep',unk(rt)));oo=grouped('opening',live(rt));
                if 'opening_deep' in old['phases']:oo.update(grouped('opening_deep',unk(oo)))
                group=sorted((k for k in oo if oo[k]),key=lambda k:(oo[k]!=1,k))[:2048];(t/'masks').write_bytes(array.array('I',group).tobytes());(t/'opening').write_text(' '.join(map(str,op)));(t/'input').write_text(' '.join(map(str,sum(rows,[])+sum(left,[])+[ins]+post)))
                for target in missing:
                    stat=list(map(int,cmd('/w/query',67,4096,12,12,0,target).split()));rec['queries'][target]=stat;nc=0
                    for line in (t/'hits').read_text().splitlines():
                        m,*kd=map(int,line.split());assert replay(kd,rows,left,ins,post,m,True)==target and sorted(kd)==list(range(83));init=invert_prefix(kd,op);rec['added'].setdefault(target,dict(tape=m,fork=kd,initial=init));nc+=1
                    assert nc==stat[1];rec.setdefault('proven_out',[])
                    if len(group)==len(live(oo)) and stat[0]==len(group):rec['proven_out'].append(target)
            print(name,'old',len(rec['known']),'added',len(rec['added']),'upper',len(upper),flush=True)
            (D/'partners.json').write_text(json.dumps(res,separators=(',',':')))

if __name__=='__main__':main()
