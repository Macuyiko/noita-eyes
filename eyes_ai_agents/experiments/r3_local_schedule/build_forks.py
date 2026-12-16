from pathlib import Path
p=Path(__file__).resolve().parent
s=(p.parent/'r3_shared_prefix/fork.cpp').read_text()
a=s.index('    int solve(');b=s.index('\n};',a)
s=s[:a]+'''    array<array<int,16>,2> support{};
    array<array<int,16>,2> decision{};
    bool saturated() const{
        for(int j=0;j<2;j++)for(int t=0;t<int(rows[j].size());t++)
            if(support[j][t]!=3)return false;
        return true;
    }
    void scan(int panel,int tick,const State& state,const Perm& deck){
        if(++nodes>limit)return;
        if(tick==int(rows[panel].size())){
            if(!match(state))return;
            if(panel){
                for(int j=0;j<2;j++)for(int t=0;t<int(rows[j].size());t++)
                    support[j][t]|=1<<decision[j][t];
                return;
            }
            Perm root;iota(root.begin(),root.end(),0);
            scan(1,0,state,root);return;
        }
        int c=rows[panel][tick];
        for(bool space:{false,true}){
            auto newstate=state;
            if(!observe(newstate,deck,c,space))continue;
            decision[panel][tick]=space;
            Perm next;
            for(int a=0;a<N;a++)next[a]=deck[space?trigger[a]:(a+s)%N];
            scan(panel,tick+1,newstate,next);
            if(nodes>limit||saturated())return;
        }
    }
'''+s[b:]
a=s.index('            int status=solver.solve')
s=s[:a]+'''            solver.scan(0,0,state,deck);
            #pragma omp critical
            {
                cout<<j.id<<" "<<j.s<<" "<<j.k<<" "<<a<<" "<<b<<" "<<common<<" "<<n<<" "<<solver.nodes;
                for(int p=0;p<2;p++){cout<<" ";for(int t=0;t<n;t++)cout<<(solver.nodes>solver.limit?3:solver.support[p][t]);}
                cout<<endl;
            }
        }
    }
}
'''
(p/'forks.cpp').write_text(s)
