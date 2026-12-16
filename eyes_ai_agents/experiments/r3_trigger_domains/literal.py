from inputs import HERE
s=(HERE/'two.cpp').read_text()
a=s.index('bool two(')
b=s.index('bool solve(',a)
literal='''bool two(State& A,State& B,State& C,int c,int d,int s,const Move& f,const Move& inv){
    State U{},V{},W{};
    int image[2][N];
    for(int p=0;p<N;p++){
        image[0][p]=(p+N-s)%N;
        image[1][p]=__builtin_ctzll((unsigned long long)(inv.apply(Mask(1)<<p)|1));
        Mask m=inv.apply(Mask(1)<<p);
        image[1][p]=(unsigned long long)m?__builtin_ctzll((unsigned long long)m):64+__builtin_ctzll((unsigned long long)(m>>64));
    }
    for(int alpha=0;alpha<2;alpha++)for(int beta=0;beta<2;beta++){
        State x{},y{},z{};bool ok=true;
        for(int label=0;label<N;label++){
            for(int p=0;p<N;p++){
                int q=image[alpha][p],r=image[beta][q];
                if(label==c&&(p==0)!=alpha)continue;
                if(label==d&&(q==0)!=beta)continue;
                if(!(A[label]>>p&1)||!(B[label]>>q&1)||!(C[label]>>r&1))continue;
                x[label]|=Mask(1)<<p;y[label]|=Mask(1)<<q;z[label]|=Mask(1)<<r;
            }
            if(!x[label]){ok=false;break;}
        }
        if(ok)for(int p=0;p<N;p++){U[p]|=x[p];V[p]|=y[p];W[p]|=z[p];}
    }
    if(!U[c])return false;
    A=U;B=V;C=W;return true;
}
'''.replace('        image[1][p]=__builtin_ctzll((unsigned long long)(inv.apply(Mask(1)<<p)|1));\n','')
(HERE/'literal.cpp').write_text(s[:a]+literal+s[b:])
jobs=(HERE/'fork.jobs').read_text().splitlines()
dead={tuple(map(int,l.split()[:3])) for l in (HERE/'two.out').read_text().splitlines() if l.endswith(' 0')}
(HERE/'literal.jobs').write_text('\n'.join(l for l in jobs if tuple(map(int,l.split()[:3])) in dead))
(HERE/'literal.in').write_bytes((HERE/'eyes.in').read_bytes())
