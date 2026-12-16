from pathlib import Path
HERE=Path(__file__).resolve().parent;OLD=HERE.parent/'eyes_bit_wiring'
s=(OLD/'search.cpp').read_text().replace('long long tried=', 'int block; bool strict; long long tried=')
s=s.replace('bitset<84> ways;', '''bool forbidden[256]={};int firstmask=(1<<block)-1;
    for(int x=0;x<256;++x)forbidden[x]=strict?blocks[orbit[x]].count()==1:(x==0||x==255||x==firstmask||x==(255^firstmask));
    bitset<84> ways;''')
s=s.replace('for(auto &m:blocks){ways','for(auto &m:blocks){if(forbidden[m._Find_first()])continue;ways')
s=s.replace('if(blocks[orbit[x]].count()<','if(forbidden[x]||blocks[orbit[x]].count()<')
s=s.replace('if((m&required).none()','if(!forbidden[m._Find_first()]&&(m&required).none()')
s=s[:s.index('int main(int argc')]+'''
int main(int argc,char**argv){
    assert(argc==5);ifstream fin(argv[1]);ofstream out(argv[2]);block=atoi(argv[3]);strict=atoi(argv[4]);
    vector<Edge> edges;for(int k,a,b;fin>>k>>a>>b;){edges.push_back({a,2*k,b});edges.push_back({b,2*k+1,a});}
    auto cs=graph(edges);Perm p={0,1,2,3,4,5,6,7};map<pair<Perm,Perm>,Perm> reps;vector<Perm> all;
    do{
        bool ok=true;for(int i=0;i<block;++i)if(p[i]>=block)ok=false;if(!ok)continue;
        all.push_back(p);auto l=p,r=p;for(int i=block;i<8;++i)l[i]=i;for(int i=0;i<block;++i)r[i]=i;
        reps.emplace(make_pair(type(l),type(r)),p);
    }while(next_permutation(p.begin(),p.end()));
    vector<Edge> first;for(auto e:edges)if(e.k<2)first.push_back(e);
    int need=graph(first).front().nodes.size();
    for(auto &kv:reps){auto a=kv.second;auto t=table(a);int longest=0;
        for(int v=0;v<256;++v){int x=v,j=0;do{x=t[x];++j;}while(x!=v);longest=max(longest,j);}
        if(longest<need)continue;
        for(auto b:all)if(fit(a,b,cs,out))goto done;
    }
    done:cout<<tried<<" "<<orbit_ok<<" "<<options_ok<<" "<<capped<<"\\n";
}
'''
(HERE/'search.cpp').write_text(s)
