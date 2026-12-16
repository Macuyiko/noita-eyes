"""Independent column-bitset oracle for every shared-slot projection entry."""
from opening import *


def reference(rows,ins,post,reveal):
    allbits=(1<<83)-1;normal=(1<<37)-2; inverse=[G.index(i) for i in range(83)]
    lut=[[sum(1<<G[k+j] for j in range(min(8,83-k)) if a>>j&1) for a in range(256)] for k in range(0,83,8)]
    seq=list(zip(rows[0],rows[1]))+[(ins,None)]+[(reveal[j] if j<len(reveal) else None,c) for j,c in enumerate(post)]
    buf=bytearray()
    for c in range(83):
        live=[allbits]*83
        for t in reversed(range(67)):
            w,e=seq[t];new=[]
            for i in range(83):
                available=(1<<i) if w==c else allbits ^ (1<<i) if w is not None else allbits;val=0
                for mode,allowed,successor in [(0,normal,(i-37)%83),(1,1,inverse[i])]:
                    h=available&allowed
                    if not h:continue
                    jset=live[successor]
                    if t!=33:
                        if mode:jset=sum(table[q] for table,q in zip(lut,jset.to_bytes(11,'little')))
                        else:jset=(jset<<37|jset>>46)&allbits
                    if c==e:jset&=h
                    elif e is not None and not (h&(h-1)):jset&=allbits^h
                    val|=jset
                new.append(val)
            live=new
        for row in live:buf.extend(row.to_bytes(11,'little'))
    return bytes(buf)


def main():
    src='''#include <fstream>
    #include <iostream>
    using namespace std;const int N=83;int L[2][33],ins,post[33],ai[N],gi[N];\n'''+(D/'joint.inc').read_text()+'''
    int main(){for(int i=0;i<83;i++){ai[(i+37)%83]=i;gi[i<=41?82-2*i:2*i-83]=i;}ifstream f("input");for(auto& r:L)for(int& x:r)f>>x;f>>ins;for(int& x:post)f>>x;initJoint();ofstream o("dp",ios::binary);for(int c=0;c<83;c++)for(int i=0;i<83;i++)for(int z=0;z<11;z++){char v=0;for(int j=0;j<8&&8*z+j<83;j++)if(posOK[c][i][8*z+j])v|=1<<j;o.write(&v,1);}}'''
    ans={};rng=random.Random(118890);rho=rng.sample(range(83),83);p=json.loads(FILE.read_bytes())['full']
    with tempfile.TemporaryDirectory(dir=Path(os.environ['LOCALAPPDATA'])/'Temp/opencode') as tmp:
        t=Path(tmp)
        def cmd(exe,*args):subprocess.run(['docker','run','--rm','--cpus=2','--mount',f'type=bind,source={tmp},target=/w','-w','/w','--entrypoint',exe,IMG,*map(str,args)],check=True,timeout=120)
        (t/'s.cpp').write_text(src);cmd('g++','-O3','s.cpp','-o','check')
        for name,rs,ls,ins,post,truth,deck in cases():
            if truth is not None:
                w=decode(decode(deck,rs[0])[0],ls[0]+[ins])[0];e=decode(decode(deck,rs[1])[0],ls[1])[0];right=emit(w,decode(e,post)[1]);
            else:right=p['W4'][68:101] if name=='Eyes' else [rho[c] for c in p['W4'][68:101]]
            ans[name]={};(t/'input').write_text(' '.join(map(str,sum(ls,[])+[ins]+post)))
            for n in (4,12,33):
                (t/'reveal').write_text(' '.join(map(str,[n,*right[:n]])));cmd('/w/check');buf=(t/'dp').read_bytes();assert buf==reference(ls,ins,post,right[:n]);ans[name][n]=H(buf)
                if truth is not None:
                    w=decode(deck,rs[0])[0];e=decode(deck,rs[1])[0];assert all(buf[(c*83+w.index(c))*11+e.index(c)//8]>>(e.index(c)%8)&1 for c in range(83))
    (D/'projection_audit.json').write_text(json.dumps(dict(tables=ans,script=H(Path(__file__).read_bytes()),native=H((D/'joint.inc').read_bytes())),indent=2));print('12 full projections match; true control slots retained')

if __name__=='__main__':main()
