from inputs import HERE
s=(HERE/'prefix.cpp').read_text()
a=s.index('bool propagate(')
s=s[:a]+'''bool literal(State& A,State& B,int c) const {
        State u{},v{};
        for(int mode:{0,1}){
            State x{},y{};
            for(int label=0;label<N;label++)for(int p=0;p<N;p++){
                int q=(p+N-s)%N;
                if(mode&&q<27)q=26-q;
                if(label==c && (p==0)!=bool(mode))continue;
                if((A[label]>>p&1)&&(B[label]>>q&1)){x[label]|=Mask(1)<<p;y[label]|=Mask(1)<<q;}
            }
            bool valid=true;
            for(auto m:x)if(!m)valid=false;
            if(valid)for(int label=0;label<N;label++){u[label]|=x[label];v[label]|=y[label];}
        }
        if(!u[c])return false;
        A=u;B=v;return true;
    }
    '''+s[a:]
s=s.replace('if(!step(v[t],v[t+1],r[t],s,f,inv))return false;','if(!literal(v[t],v[t+1],r[t]))return false;')
(HERE/'literal.cpp').write_text(s)
