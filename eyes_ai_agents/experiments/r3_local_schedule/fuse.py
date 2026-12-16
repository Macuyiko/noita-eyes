from pathlib import Path
p=Path(__file__).resolve().parent
s=(p/'schedule.cpp').read_text()
s=s.replace('    #pragma omp parallel for', '''    map<tuple<int,int,int>,array<string,9>> constraints;
    ifstream mm(tag+".mask");int family,stride,width;
    while(mm>>family>>stride>>width){
        auto& r=constraints[{family,stride,width}];for(auto& m:r)mm>>m;
    }
    #pragma omp parallel for''')
s=s.replace('        auto legal=[&](int pattern,int history,int z){\n            return pattern<0||compat[pattern][history][z];\n        };','''        vector<int> extra(trie.size(),3);
        const auto& bits=constraints.at({j.id,j.s,j.k});
        for(int p=0;p<9;p++)for(int n=0;n<int(paths[p].size());n++)
            extra[paths[p][n]]&=bits[p][n]-'0';
        auto legal=[&](Child edge,int history,int z){
            return (extra[edge.node]>>z&1)&&(edge.pattern<0||compat[edge.pattern][history][z]);
        };''')
s=s.replace('legal(edge.pattern,h,z)','legal(edge,h,z)')
(p/'fused.cpp').write_text(s)
