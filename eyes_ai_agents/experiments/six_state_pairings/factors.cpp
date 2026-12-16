#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
constexpr int symbols=83;

struct Test {
    int h,max_nodes,nodes=0;
    std::vector<int> row;
    std::array<std::array<int,8>,symbols> next;
    std::array<unsigned,symbols> from{},to{};

    Test(int states,int budget,std::vector<int> cells)
        :h(states),max_nodes(budget),row(std::move(cells)) {
        for (auto& values:next) values.fill(-1);
    }

    int extend(int i,int state) {
        if (nodes++>=max_nodes) return 2;
        if (i==int(row.size())) return 1;
        int c=row[i],known=next[c][state];
        unsigned pos=1U<<state;
        if (to[c]&pos) return 0;
        if (known>=0) return extend(i+1,known);
        for (int d:{1,-1}) {
            if (!i && d<0) break;
            int target=(h+state+d)%h;
            unsigned dest=1U<<target;
            if (from[c]&dest) continue;
            auto before=to[c];
            from[c]|=pos;
            to[c]|=dest;
            next[c][state]=target;
            int result=extend(i+1,target);
            if (result) return result;
            from[c]^=pos;
            to[c]=before;
            next[c][state]=-1;
        }
        return 0;
    }
};

int main(int argc,char** argv) {
    if (argc!=4) return 1;
    std::ifstream in(argv[1]);
    std::ofstream out(argv[2]);
    int cases,budget=std::stoi(argv[3]);
    in>>cases;
    for (int i=0;i<cases;++i) {
        int h,n;
        in>>h>>n;
        std::vector<int> row(n);
        for (int& c:row) in>>c;
        Test test(h,budget,std::move(row));
        int status=test.extend(0,0);
        out<<status<<' '<<test.nodes<<'\n';
    }
    return in && out ? 0 : 2;
}
