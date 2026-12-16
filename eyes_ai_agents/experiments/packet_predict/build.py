from prepare import HERE
s=(HERE/'predict.cpp').read_text()
a=s.index('    #pragma omp parallel for')
b=s.index('        set<int> named',a)
s=s[:a]+'''    #pragma omp parallel for schedule(dynamic,1) num_threads(8)
    for(int idx=0;idx<166;idx++){
        int z=0;auto E=cases[0];Edge target{idx/83,idx%83,0};
        int width=8;vector<Ops> optimal={moves(2,6)};Perm chart;
'''+s[b:]
(HERE/'frozen.cpp').write_text(s)
