from opening import *


def masks(left,ins,post,right,cw,ce,depth):
    # Independently propagate the complement relation by enumerating individual
    # pre-slot pairs. A shared read has an available head for both captures.
    live=set((i,j) for i in range(83) for j in range(83));ai=[A.index(i) for i in range(83)];gi=[G.index(i) for i in range(83)];trans=[ai,gi];full=(1<<37)-1
    for t in reversed(range(depth,67)):
        w=(left[0]+[ins]+right)[t];e=(left[1]+[None]+post)[t];nxt=set()
        for i in range(83):
            wset=1<<i if w==cw else ~(1<<i)
            for j in range(83):
                eset=1<<j if e==ce else ~(1<<j) if e is not None else -1;heads=wset&eset&full
                for z in (0,1):
                    if heads&(1 if z else full^1) and (trans[z][i],j if t==33 else trans[z][j]) in live:nxt.add((i,j));break
        live=nxt
    return live


def main():
    src='''#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <vector>
using namespace std;using M=__uint128_t;const M ALL=(M(1)<<83)-1;M bit(int i){return M(1)<<i;}int low(M m){return (uint64_t)m?__builtin_ctzll((uint64_t)m):64+__builtin_ctzll(uint64_t(m>>64));}int L[2][33],ins,post[33],observed[33],nr=33,ai[83],gi[83],G[83];\n'''+(D/'look.inc').read_text()+'''
 int main(){for(int i=0;i<83;i++){ai[(i+37)%83]=i;G[i]=(i<=41?82-2*i:2*i-83);gi[G[i]]=i;}ifstream in("input");for(auto& row:L)for(int& v:row)in>>v;in>>ins;for(int& v:post)in>>v;for(int& v:observed)in>>v;initLook();ofstream out("audit",ios::binary);for(auto& t:look){out.put(t.w);out.put(t.e);out.write((char*)t.p,sizeof(t.p));}}'''
    ans={};p=json.loads(FILE.read_bytes())['full'];rho=random.Random(118890).sample(range(83),83)
    with tempfile.TemporaryDirectory(dir=Path(os.environ['LOCALAPPDATA'])/'Temp/opencode') as tmp:
        t=Path(tmp)
        def call(exe,*args):subprocess.run(['docker','run','--rm','--cpus=2','--mount',f'type=bind,source={tmp},target=/w','-w','/w','--entrypoint',exe,IMG,*args],timeout=120,check=True)
        (t/'c.cpp').write_text(src);call('g++','-std=c++17','-O3','c.cpp','-o','c')
        for name,rs,ls,ins,post,truth,deck in cases():
            if deck:
                w,ww=decode(decode(deck,rs[0])[0],ls[0]+[ins]);e,eh=decode(decode(deck,rs[1])[0],ls[1]);right=emit(w,decode(e,post)[1]);wf=decode(deck,rs[0])[0];ef=decode(deck,rs[1])[0];frames=[]
                for h in eh+[None]:
                    frames.append(([wf.index(c) for c in range(83)],[ef.index(c) for c in range(83)]));
                    if h is not None:wf=[wf[j] for j in (G if h==0 else A)];ef=[ef[j] for j in (G if h==0 else A)]
            else:right=p['W4'][68:101] if name=='Eyes' else [rho[c] for c in p['W4'][68:101]]
            (t/'input').write_text(' '.join(map(str,sum(ls,[])+[ins]+post+right)));call('/w/c');buf=(t/'audit').read_bytes();stride=2+34*83*16;assert len(buf)%stride==0;nn=len(buf)//stride
            for k in range(nn):
                base=k*stride;cw,ce=buf[base:base+2];get=lambda depth,i:int.from_bytes(buf[base+2+(depth*83+i)*16:base+18+(depth*83+i)*16],'little')
                if deck:
                    for depth,(w,e) in enumerate(frames):assert get(depth,w[cw])>>e[ce]&1
                if k in (0,nn-1,nn-5):
                    for depth in (0,17,32,33):assert masks(ls,ins,post,right,cw,ce,depth)=={(i,j) for i in range(83) for j in range(83) if get(depth,i)>>j&1}
            ans[name]=dict(tables=nn,sha=H(buf),exact_comparisons=12,planted_memberships=nn*34 if deck else 0)
    (D/'look_audit.json').write_text(json.dumps(dict(cases=ans,script=H(Path(__file__).read_bytes()),native=H((D/'look.inc').read_bytes())),indent=2));print('All independent pair projection checks passed')

if __name__=='__main__':main()
