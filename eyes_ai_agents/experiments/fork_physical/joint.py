from opening import *


def compiled():
    inc=(D/'opening.inc').read_text(); marker='struct Both: Search {'
    methods='''P rel;void include(int c){if(group[c]<0){int g=n++;group[c]=g;members[g].push_back(c);start[g]=ALL;for(int i=0;i<N;i++){base[c][i]=slot[c][i]=i;footprint[g][i]=bit(i);}}}
    bool edges(Domains& d){for(int iter=0;iter<2;iter++)for(int i=0;i<nr;i++){int x=post[i],y=observed[i],a=group[x],b=group[y];M u=0,v=0;for(M m=d[a];m;m&=m-1){int k=low(m),l=base[y][rel[slot[x][k]]];if((d[b]&bit(l))&&(a!=b||k==l)){u|=bit(k);v|=bit(l);}}if(!u)return false;d[a]=u;d[b]=v;}return true;}
    bool jointPack(Domains& d){if(++nodes>cap){capped=true;return false;}if(!prune(d)||!edges(d))return false;int g=-1,k=84;for(int i=0;i<n;i++){int z=pop(d[i]);if(z>1&&z<k){k=z;g=i;}}if(g<0)return Search::pack(d);for(M m=d[g];m&&!capped;m&=m-1){auto v=d;v[g]=bit(low(m));if(jointPack(v))return true;}return false;}
    '''
    inc=inc.replace(marker,(D/'joint.inc').read_text()+marker+methods).replace('for(int c=0;c<N;c++)if(group[c]>=0 && !narrow(start,c,preSlots[c]))return false;', '''for(int i=0;i<nr;i++)include(observed[i]);P iw,ie;for(int j=0;j<N;j++){iw[fw[j]]=j;ie[fe[j]]=j;}for(int c=0;c<N;c++)if(group[c]>=0){M m=0;for(M v=preSlots[c];v;v&=v-1){int q=low(v);if(posOK[c][iw[q]][ie[q]])m|=bit(q);}if(!narrow(start,c,m))return false;}''').replace('if(t==67&&r==20)return pack(d);','if(t==34&&!edges(d))return false;if(t==67&&r==20)return jointPack(d);').replace('if(run(t+1,r,f,move(w,u),rev,next))return true;', 'P nw=move(w,u);for(int j=0;j<N;j++)rel[f[j]]=nw[j];if(run(t+1,r,f,nw,rev,next))return true;');src=(D/'solve.cpp').read_text().replace('int main(int argc',inc+'\nint main(int argc').replace('ifstream in("input");','prepareOpening();ifstream in("input");').replace('if(!in)return 3;','if(!in)return 3;initJoint();').replace('Search s{}','Both s{}').replace('s.dfs(0,s.fe,s.fw,s.start)','s.run(0,0,s.fe,s.fw,I,s.start)').replace('for(int i=0;i<(int)masks.size();i++){if(chrono', 'for(int i=0;i<(int)masks.size();i++){if(done.load())continue;if(chrono').replace('#pragma omp parallel for schedule(dynamic,8)','std::atomic<bool> done{false};\n    #pragma omp parallel for schedule(dynamic,8)').replace('if(ok&&!probe){','if(ok&&!probe){done.store(true);');return src


def main():
    old=json.loads((D/'opening_result.json').read_bytes());base=json.loads((D/'result.json').read_bytes());p=json.loads(FILE.read_bytes())['full'];rn=random.Random(118890);rho=rn.sample(range(83),83);src=compiled();res=dict(hashes={p.name:H(p.read_bytes()) for p in [D/'JOINT_PLAN.md',Path(__file__),D/'joint.inc',D/'opening_result.json',FILE]},code=H(src.encode()),cases={})
    with tempfile.TemporaryDirectory(dir=Path(os.environ['LOCALAPPDATA'])/'Temp/opencode') as tmp:
        t=Path(tmp)
        def cmd(exe,*args):return subprocess.check_output(['docker','run','--rm','--cpus=12','--mount',f'type=bind,source={t},target=/w','-w','/w','--entrypoint',exe,IMG,*map(str,args)],text=True,timeout=220)
        for s,exe in [(src,'joint'),((B/'transport.cpp').read_text(),'prepare')]:
            (t/'s.cpp').write_text(s);cmd('g++','-std=c++17','-O3','-fopenmp','s.cpp','-o',exe)
        for name,rs,ls,ins,post,truth,deck in cases():
            rec={};res['cases'][name]=rec
            op=old['cases'][name]['opening'];(t/'opening').write_text(' '.join(map(str,op)));(t/'input').write_text(' '.join(map(str,sum(rs,[])+sum(ls,[])+[ins]+post)))
            if truth is None:b=gzip.decompress((B/'candidate_masks.u32.gz').read_bytes());right=p['W4'][68:101];right=[rho[c] for c in right] if name=='rename' else right
            else:
                parts=[]
                for r,l in zip(rs,ls):
                    a=census(r);parts.extend([len(r),*r,l[0],len(a),*a]);
                parts.extend(v for edge in zip(ls[1],ls[0]) for v in edge);(t/'in').write_text(' '.join(map(str,parts)));cmd('/w/prepare');b=(t/'pairs').read_bytes();w=decode(decode(deck,rs[0])[0],ls[0]+[ins])[0];e=decode(decode(deck,rs[1])[0],ls[1])[0];right=emit(w,decode(e,post)[1]);assert invert_prefix(deck,op)
            def load(k,gg):
                group=sorted(gg);random.Random(118895).shuffle(group);pre=(base['cases'][name]['phases']|old['cases'][name]['phases'])[k];st=gzip.decompress((D/f'{name}_{k}.z').read_bytes());assert H(st)==pre['status_sha'] and H(array.array('I',group).tobytes())==pre['group_hash'];return dict(zip(group,st))
            live=lambda q:[k for k,v in q.items() if v];unk=lambda q:[k for k,v in q.items() if v>=2];rt=load('right',live(load('left',live(load('prefix8',unpack(b))))));rt.update(load('right_deep',unk(rt)));oo=load('opening',live(rt));oo.update(load('opening_deep',unk(oo)));group=live(oo);rec['initial_tapes']=len(group)
            for n,cap in [(4,4096),(12,4096),(33,4096),(33,65536)]:
                if not group or (cap>4096 and rec['33/4096']['witnesses']):break
                group=sorted(group);random.Random(118899).shuffle(group);(t/'masks').write_bytes(array.array('I',group).tobytes());(t/'reveal').write_text(' '.join(map(str,[n,*right[:n]])));rr=list(map(int,cmd('/w/joint',67,cap,180,12,0,-1).split()));st=(t/'status').read_bytes();assert rr[:4]==[st.count(i) for i in range(4)];dd=dict(zip(group,st));assert truth not in dd or dd[truth]!=0;hits=[]
                for ln in (t/'hits').read_text().splitlines():
                    m,*d=map(int,ln.split());replay(d,rs,ls,ins,post,m,True);initial=invert_prefix(d,op);w=decode(decode(d,rs[0])[0],ls[0]+[ins])[0];e=decode(decode(d,rs[1])[0],ls[1])[0];heads=decode(e,post)[1];forecast=emit(w,heads);assert forecast[:n]==right[:n];hits.append(dict(mask=m,fork=d,initial=initial,completion=forecast));
                assert len(hits)==rr[1];rec[f'{n}/{cap}']=dict(report=rr,witnesses=hits,status_sha=H(st),group_sha=H((t/'masks').read_bytes()),true_status=dd.get(truth));(D/f'joint_{name}_{n}_{cap}.z').write_bytes(gzip.compress(st,mtime=0));group=live(dd);print(name,n,cap,rr,flush=True);(D/'joint.json').write_text(json.dumps(res,separators=(',',':')))

if __name__=='__main__':main()
