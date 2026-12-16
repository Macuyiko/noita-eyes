from inputs import HERE
s=(HERE.parent/'r3_front_exact/strong.cpp').read_text()
s=s.replace('#include "../r3_trigger_domains/sweep.cpp"','#include "../r3_trigger_domains/sweep.cpp"')
s=s.replace('int s,width,limit,nodes=0;','int s,width,limit,nodes=0;\n    int probes=0;')
s=s.replace('for(int round=0;round<8;round++){','''for(int round=0;round<5;round++){
            // Identical state plus identical ciphertext gives the same update.
            // Distinct outputs also preserve common state if both are known
            // to choose the same update.
            for(int a=0;a<int(rows.size());a++)for(int b=0;b<a;b++){
                for(int t=0;t<int(min(rows[a].size(),rows[b].size()));t++){
                    auto& x=state[a][t];auto& y=state[b][t];
                    for(int c=0;c<N;c++){x[c]&=y[c];y[c]=x[c];if(!x[c])return false;}
                    int c=rows[a][t],d=rows[b][t];if(c==d)continue;
                    int za=(x[c]&1)?(one(x[c])?1:-1):0;
                    int zb=(y[d]&1)?(one(y[d])?1:-1):0;
                    if(za<0||za!=zb)break;
                }
            }
''')
z=s.index('    int visit(')
s=s[:z]+'''    bool probe(Data& domains,int depth,Perm& chart){
        if(!propagate(domains,chart))return false;
        if(depth>2)return true;
        for(int pass=0;pass<2;pass++){
            auto size=[&](Mask m){return count(m);};
            vector<array<int,3>> schedule;
            for(int p=0;p<int(rows.size());p++){
                for(int t=0;t<int(min(rows[p].size(),size_t(30)));t++){
                    int c=rows[p][t];Mask d=domains[p][t][c];
                    if((d&1)&&!one(d))schedule.push_back({t,p,c});
                }
            }
            sort(schedule.begin(),schedule.end());
            int budget=depth==0?36:8;
            for(auto [t,p,c]:schedule){
                Mask d=domains[p][t][c];
                if(!(d&1)||one(d))continue;
                if(!budget--)break;
                auto normal=domains,trigger=domains;
                normal[p][t][c]&=ALL^1;trigger[p][t][c]&=1;
                probes+=2;
                Perm unused;
                bool x=propagate(normal,unused),y=propagate(trigger,unused);
                if(!x&&!y)return false;
                if(!x)domains=move(trigger);
                else if(!y)domains=move(normal);
                else for(int a=0;a<int(rows.size());a++)for(int b=0;b<int(domains[a].size());b++)
                    for(int m=0;m<N;m++)domains[a][b][m]=normal[a][b][m]|trigger[a][b][m];
            }
        }
        return propagate(domains,chart);
    }
'''+s[z:]
s=s.replace('int visit(Data& domains){','int visit(Data& domains,int depth=0){')
s=s.replace('if(!propagate(domains,chart))return 0;','if(!probe(domains,depth,chart))return 0;')
s=s.replace('visit(branch);','visit(branch,depth+1);')
s=s.replace('Search solver{rows,s,width,limit,0,Move(G)','Search solver{rows,s,width,limit,0,0,Move(G)')
s=s.replace('<<solver.nodes<<"\\n"','<<solver.nodes<<" "<<solver.probes<<"\\n"')
(HERE/'probe.cpp').write_text(s)
