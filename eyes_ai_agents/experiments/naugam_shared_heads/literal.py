"""Per-head swap/rotate oracle; no two-destination domain shortcut."""
class Literal:
    def __init__(self,n,d,s):self.n=n;self.d=d;self.s=s;self.all=(1<<n)-1
    def rotate(self,v,s):
        s%=self.n
        if not s:return v&self.all
        return((v<<s)|(v>>(self.n-s)))&self.all
    def swap(self,v,h):
        j=(h+self.d)%self.n
        return v^((1<<h)|(1<<j))if h!=j and((v>>h)^(v>>j))&1 else v
    def choices(self,H):
        while H:
            b=H&-H;H^=b;yield b.bit_length()-1
    def forward(self,F,H,emit):
        result=0
        for h in self.choices(H):
            allowed=(1<<h)if emit else self.all^(1<<h)
            result|=self.rotate(self.swap(F&allowed,h),self.s)
        return result
    def backward(self,B,H,emit):
        result=0;unrotated=self.rotate(B,-self.s)
        for h in self.choices(H):
            allowed=(1<<h)if emit else self.all^(1<<h)
            result|=self.swap(unrotated,h)&allowed
        return result
    def support(self,F,B,H,emit):
        result=0;unrotated=self.rotate(B,-self.s)
        for h in self.choices(H):
            allowed=(1<<h)if emit else self.all^(1<<h)
            if F&self.swap(unrotated,h)&allowed:result|=1<<h
        return result
def regular(row,card,param,heads,root):
    n,d,s,k=param;oracle=Literal(n,d,s);F=[root]
    for c,H in zip(row,heads):F.append(oracle.forward(F[-1],H,c==card))
    B=[0]*(len(row)+1);B[-1]=oracle.all
    for t in range(len(row)-1,-1,-1):B[t]=oracle.backward(B[t+1],heads[t],row[t]==card)
    supports=[oracle.support(F[t],B[t+1],H,row[t]==card)for t,H in enumerate(heads)]
    return supports,root&B[0],bool(F[-1]),F,B
