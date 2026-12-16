from pathlib import Path
p=Path(__file__).resolve().parent
s=(p/'search.cpp').read_text()
a=s.index('    bool replay(')
s=s[:a]+'''    void filterMatching(State& root,const Perm& chart)const{
        State reachable{};
        for(int p=0;p<N;p++){
            int label=chart[p];
            reachable[p]=root[label];
        }
        for(int k=0;k<N;k++)for(int p=0;p<N;p++)
            if(reachable[p]>>k&1)reachable[p]|=reachable[k];
        for(int p=0;p<N;p++){
            int label=chart[p];Mask allowed=0;
            for(int q=0;q<N;q++)if(reachable[q]>>p&1)allowed|=Mask(1)<<q;
            root[label]&=allowed;
        }
    }
'''+s[a:]
s=s.replace('if(!match(root,chart))return false;','if(!match(root,chart))return false;\n            filterMatching(root,chart);')
(p/'strong.cpp').write_text(s)
