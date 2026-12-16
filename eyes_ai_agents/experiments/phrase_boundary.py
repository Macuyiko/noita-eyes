from phrase_fold import *
import subprocess,collections
F=Path(__file__)
W=words()
fields=[23,37,64,65,67,68]
def masks():
    for x,z in itertools.permutations([None,25,26],2):
        for bits in range(128):
            if bits&(bits<<1):continue
            for edit in (58,86):
                m=['?']*87
                for h in [*range(24,37),*range(80,87),58]:m[h]='0'
                if x is not None:m[x]='1'
                if z is not None:m[z+56]='1'
                m[edit]='1'
                for i in range(7):
                    if bits>>i&1:m[29+i]='1'
                for h in fields:m[h]='1'
                for w in W.values():
                    for a,b in zip(w,w[1:]):
                        if m[a]=='1' and m[b]=='?':m[b]='0'
                        if m[b]=='1' and m[a]=='?':m[a]='0'
                if all(all(m[a]+m[b]!='11'for a,b in zip(w,w[1:]))for w in W.values()):yield ''.join(m)
class Test:
    def __init__(self,d,begin=24):
        self.p=subprocess.Popen(['tmp/phrase_boundary.exe'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        self.p.stdin.write('3\n')
        for k,w in W.items():
            r=list(zip(w[begin-1:],d[k][begin:]))
            self.p.stdin.write(str(len(r))+' '+' '.join(f'{a} {b}'for a,b in r)+'\n')
    def check(self,ms):
        if not ms:return []
        self.p.stdin.write(str(len(ms))+'\n'+'\n'.join(ms)+'\n');self.p.stdin.flush()
        out=self.p.stdout.readline().strip()
        assert len(out)==len(ms)
        return [s for s,c in zip(ms,out)if c=='1']
    def close(self):
        self.p.stdin.write('0\n');self.p.stdin.close();assert self.p.wait()==0
if __name__=='__main__':
    ms=list(masks());print(len(ms),len(set(ms)))
    test=Test(D);a=test.check(ms);test.close()
    print(len(a),collections.Counter((s[24:28],s[80:84],s[58])for s in a))
    print(a[:2])
