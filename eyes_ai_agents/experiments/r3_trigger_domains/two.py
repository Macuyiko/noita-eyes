from inputs import HERE
s=(HERE/'sweep.cpp').read_text()
a=s.index('bool solve(')
s=s[:a]+'''bool two(State& A,State& B,State& C,int c,int d,int s,const Move& f,const Move& inv){
    State U{},V{},W{};
    for(int q=0;q<4;q++){
        auto ba=[&](Mask x){return (q&1)?f.apply(x):rot(x,s);};
        auto bb=[&](Mask x){return (q&2)?f.apply(x):rot(x,s);};
        auto fa=[&](Mask x){return (q&1)?inv.apply(x):rot(x,N-s);};
        auto fb=[&](Mask x){return (q&2)?inv.apply(x):rot(x,N-s);};
        Mask first=q&1?Mask(1):ALL^1,second=q&2?Mask(1):ALL^1;
        if(!(A[c]&first&ba(B[c]&bb(C[c])))||!(B[d]&second&bb(C[d])))continue;
        State a,b,z;
        bool ok=true;
        for(int p=0;p<N;p++){
            Mask mid=B[p]&bb(C[p]);if(p==d)mid&=second;
            a[p]=A[p]&ba(mid);if(p==c)a[p]&=first;
            if(!a[p]){ok=false;break;}
            b[p]=fa(a[p]);z[p]=fb(b[p]);
        }
        if(ok)for(int p=0;p<N;p++){U[p]|=a[p];V[p]|=b[p];W[p]|=z[p];}
    }
    if(!U[c])return false;
    A=U;B=V;C=W;return true;
}
'''+s[a:]
s=s.replace('if(!step(a[t],a[t+1],r[t],j.s,f,inv))return false;', '''if(!step(a[t],a[t+1],r[t],j.s,f,inv))return false;
                    if(t+1<int(r.size())&&!two(a[t],a[t+1],a[t+2],r[t],r[t+1],j.s,f,inv))return false;''')
(HERE/'two.cpp').write_text(s)
