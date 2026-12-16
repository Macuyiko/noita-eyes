#include <map>

int main(int argc,char** argv) {
    if (argc!=3) return 1;
    std::ifstream in(argv[1]);
    std::ofstream out(argv[2]);
    Join work(in,5000000,30);
    using LayoutKey=std::pair<int,int>;
    int cases;
    in>>cases;
    std::vector<std::vector<std::tuple<int,int,int>>> inventory(cases);
    std::map<LayoutKey,Pile> catalogue;
    std::map<LayoutKey,bool> finished;
    for (auto& part:inventory) {
        int count;
        in>>count;
        for (int i=0;i<count;++i) {
            int l,k,m;
            in>>l>>k>>m;
            part.emplace_back(l,k,m);
            catalogue.try_emplace({l,k},Pile{l,k,0,{}});
        }
    }
    if (!in) return 2;
    for (auto& [key, item]:catalogue) finished[key]=work.enumerate(item);
    out<<catalogue.size()<<'\n';
    for (auto& [key,item]:catalogue)
        out<<item.length<<' '<<item.width<<' '<<item.layouts.size()<<' '<<finished[key]<<'\n';
    auto limit=Clock::now()+std::chrono::seconds(145);
    for (int i=0;i<cases;++i) {
        work.types.clear();
        work.slots.clear();
        work.history.clear();
        work.nodes=0;
        work.deadline=std::min(limit,Clock::now()+std::chrono::seconds(30));
        bool complete=true;
        for (auto [l,k,m]:inventory[i]) {
            auto key=std::make_pair(l,k);
            auto item=catalogue[key];
            item.copies=m;
            work.types.push_back(std::move(item));
            complete &= finished[key];
        }
        std::stable_sort(work.types.begin(),work.types.end(),[](const Pile& a,const Pile& b) {
            return a.layouts.size()<b.layouts.size();
        });
        std::array<int,83> owners;
        owners.fill(-1);
        int status=Clock::now()>=limit ? 3 : work.visit(0,0,0,owners);
        if (!status && !complete) status=2;
        out<<i<<' '<<status<<' '<<work.nodes<<'\n';
        if (status==1) {
            int next=0,base=0;
            std::array<int,83> order;
            for (int c=0;c<83;++c) order[work.witness[c]]=c;
            for (auto& type:work.types) {
                for (int j=0;j<type.copies;++j) {
                    out<<type.length<<' '<<type.layouts[work.picked[next++]].first;
                    for (int r=0;r<type.length;++r) out<<' '<<order[base++];
                    out<<'\n';
                }
            }
        }
        out.flush();
    }
    return 0;
}
