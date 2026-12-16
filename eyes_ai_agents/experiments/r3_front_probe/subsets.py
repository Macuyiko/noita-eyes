from pathlib import Path
p=Path(__file__).resolve().parent
s=(p/'prefix.cpp').read_text()
a=s.index('    if(argc>6)')
b=s.index('    Perm G,P;',a)
s=s[:a]+s[b:]
a=s.index('    Search solver')
s=s[:a]+'''    for(int mask=1;mask<512;mask++){
        Rows r;
        for(int p=0;p<9;p++)if(mask>>p&1)
            r.emplace_back(rows[p].begin(),rows[p].begin()+28);
        Search solver{r,s,width,limit,0,0,Move(G),Move(P),{},backward};
        State full;full.fill(ALL);Data state;
        for(auto& w:r){
            state.emplace_back(w.size()+1,full);
            for(int t=0;t<int(w.size());t++)state.back()[t][w[t]]=(Mask(1)<<width)-1;
        }
        Perm key;
        if(!solver.propagate(state,key))cout<<s<<" "<<mask<<"\\n";
    }
}
'''
(p/'subsets.cpp').write_text(s)
