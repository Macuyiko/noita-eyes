from inputs import HERE
s=(HERE/'probe.cpp').read_text()
s=s.replace('    Perm G,P;','''    if(argc>6){
        int cut=stoi(argv[6]);int mask=argc>7?stoi(argv[7]):511;
        for(int i=8;i>=0;i--)if(!(mask>>i&1))rows.erase(rows.begin()+i);
        for(auto& r:rows)if(int(r.size())>cut)r.resize(cut);
    }
    Perm G,P;''')
a=s.index('    int result=solver.visit(state);')
s=s[:a]+'''    Perm chart;
    int result=solver.propagate(state,chart)?1:0;
    cout<<s<<" "<<result<<"\\n";
}
'''
(HERE/'prefix.cpp').write_text(s)
