struct PairDomain{int w,e;M p[34][83];};vector<PairDomain> look;
void initLook(){vector<pair<int,int>> pairs;for(int c=0;c<83;c++)pairs.emplace_back(c,c);for(int i=0;i<nr;i++){auto p=make_pair(observed[i],post[i]);if(find(pairs.begin(),pairs.end(),p)==pairs.end())pairs.push_back(p);}
 look.resize(pairs.size());for(int k=0;k<(int)pairs.size();k++){
    auto& tab=look[k];int cw=tab.w=pairs[k].first,ce=tab.e=pairs[k].second;M prev[83],next[83];fill(prev,prev+83,ALL);
    for(int t=66;t>=0;t--){int w=t<33?L[0][t]:t==33?ins:observed[t-34];int e=t<33?L[1][t]:t==33?-1:post[t-34];
    for(int i=0;i<83;i++){M ans=0;for(int z=0;z<=1;z++){
        M hs=z?bit(0):((bit(37)-1)^1);hs&=w==cw?bit(i):~bit(i);if(!hs)continue;
        M m=prev[z?gi[i]:ai[i]];if(t!=33){if(z){M v=0;for(M u=m;u;u&=u-1)v|=bit(G[low(u)]);m=v;}else m=((m<<37)|(m>>46))&ALL;}
        if(e==ce)m&=hs;else if(e>=0&&!(hs&(hs-1)))m&=~hs;
        ans|=m;}next[i]=ans;}copy(next,next+83,prev);if(t<=33)copy(prev,prev+83,tab.p[t]);}}
}
