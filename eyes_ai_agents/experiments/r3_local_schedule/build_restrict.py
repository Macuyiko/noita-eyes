from pathlib import Path
p=Path(__file__).resolve().parent
s=(p/'forks.cpp').read_text()
s=s.replace('    array<array<int,16>,2> support{};','    array<string,2> permission;\n    array<array<int,16>,2> support{};')
s=s.replace('for(bool space:{false,true}){','for(bool space:{false,true}){\n            if(!((permission[panel][tick]-\'0\')>>space&1))continue;')
s=s.replace('    #pragma omp parallel for','''    map<tuple<int,int,int>,array<string,9>> limits;
    ifstream known(argc>3?argv[3]:tag+".out");
    int i,s,k,state,lo,hi,patterns;
    while(known>>i>>s>>k>>state>>lo>>hi>>patterns){
        auto& r=limits[{i,s,k}];for(auto& flags:r)known>>flags;
    }
    #pragma omp parallel for''')
s=s.replace('            solver.scan(0,0,state,deck);','''            auto& masks=limits.at({j.id,j.s,j.k});
            solver.permission={masks[a].substr(common,n),masks[b].substr(common,n)};
            solver.scan(0,0,state,deck);''')
s=s.replace('#include <numeric>','#include <numeric>\n#include <map>\n#include <tuple>')
(p/'fork_restrict.cpp').write_text(s)
