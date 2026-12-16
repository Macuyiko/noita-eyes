from pathlib import Path
p=Path(__file__).resolve().parent
s=(p.parent/'r3_prefix_tree/seeded.cpp').read_text()
a=s.index('    #pragma omp parallel for')
s=s[:a]+'''    map<tuple<int,int,int>,array<string,9>> forced;
    ifstream flags(tag+".out");int f1,f2,f3,status,lo,hi,m;
    while(flags>>f1>>f2>>f3>>status>>lo>>hi>>m){
        auto& row=forced[{f1,f2,f3}];
        for(auto& bits:row)flags>>bits;
    }
'''+s[a:]
s=s.replace('for(auto& r:body){\n            domains.emplace_back', 'for(auto& r:body){\n            auto panel=domains.size();\n            const string& flags=forced.at({j.id,j.s,j.k})[panel];\n            domains.emplace_back')
s=s.replace('domains.back()[t][r[t]]=(Mask(1)<<j.k)-1;', '''{
                Mask width=(Mask(1)<<j.k)-1;
                domains.back()[t][r[t]]=flags[t]=='1'?(width&~Mask(1)):flags[t]=='2'?Mask(1):width;
            }''')
(p/'constrained.cpp').write_text(s)
