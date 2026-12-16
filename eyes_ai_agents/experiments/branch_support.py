from branch_binary import *
class Support(Binary):
    counts=[]
    mode=1
    exe='tmp/branch_support.exe'
    def __init__(self,w,rows):
        self.p=subprocess.Popen([self.exe],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        self.n=max(map(max,w.values()))+1
        self.p.stdin.write(str(len(w))+'\n')
        for k,r in w.items():
            assert len(r)==len(rows[k]) and all(x!=y for x,y in zip(rows[k],rows[k][1:]))
            self.p.stdin.write(str(len(r))+' '+' '.join(f'{h} {c}'for h,c in zip(r,rows[k]))+'\n')
        self.p.stdin.flush()
    def __call__(self,ordinary):
        m=bytearray(b'0'*self.n)
        for h in ordinary:m[h]=49
        self.p.stdin.write(m.decode()+str(self.mode)+'\n');self.p.stdin.flush()
        score=int(self.p.stdout.readline())
        self.counts.append(score)
        return score>=0
