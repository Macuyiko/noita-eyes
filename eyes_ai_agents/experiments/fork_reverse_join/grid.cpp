// Reuse the independent 18/15 checker but start at the full private grid.
#define main listed_frontier_main
#include "independent.cpp"
#undef main
#include <atomic>
struct T{int code;Perm f;Doms d;};vector<T> ts[2];
int main(int argc,char**argv){int useOpening=atoi(argv[2]);iota(zeroId.begin(),zeroId.end(),0);for(int j=0;j<n;j++){perm[0][j]=(j+37)%83;perm[1][j]=j<=41?82-2*j:2*j-83;}undo[0]=inverse(perm[0]);undo[1]=inverse(perm[1]);
    ifstream in("data");bool used[n]{};auto rd=[&](int&v){in>>v;used[v]=true;};for(int&v:opening){in>>v;if(useOpening)used[v]=true;}for(int i=0;i<2;i++)for(int j=0;j<13-i;j++)rd(arms[i][j]);for(auto&r:lefts)for(auto&v:r)rd(v);rd(ins);for(auto&r:rights)for(auto&v:r)rd(v);if(!in)return 2;oldp.fill(-1);newp.fill(-1);for(int i=0;i<33;i++){oldp[lefts[1][i]]=lefts[0][i];newp[rights[1][i]]=rights[0][i];}for(int c=0;c<n;c++)if(used[c]){active.push_back(c);if(newp[c]>=0)late.emplace_back(c,newp[c]);}
    auto back=[&](B v,int x,int c){return (convert(v,perm[0])&(x==c?nonzero:whole))|(convert(v,perm[1])&(x==c?1:whole^1));};
    Doms req[2];for(int c:active){B v=whole;if(useOpening)for(int x:opening)v=convert(v&(x==c?nonzero:whole),undo[0])|convert(v&(x==c?1:whole^1),undo[1]);einit[c]=v;for(int side=0;side<2;side++){v=whole;for(int i=32;i>=0;i--)v=back(v,rights[side][i],c);if(side==0){wfuture[c]=v;v=back(v,ins,c);}for(int i=32;i>=0;i--)v=back(v,lefts[side][i],c);req[side][c]=v;}}
    build_suffix();index_lib();int known=atoi(argv[3]);long long remain0=0;unsigned truearm=0;
    for(int side=0;side<2;side++)for(int m=0;m<(1<<(13-side));m++){T t;t.code=m;t.f=zeroId;t.d.fill(whole);for(int i=0;i<13-side;i++){int z=m>>i&1;t.d[arms[side][i]]&=convert(z?1:nonzero,t.f);t.f=compose(t.f,perm[z]);}B pinned=0;bool ok=true;for(int c:active){B d=t.d[c]&=einit[c]&convert(req[side][c],t.f);if(!d||(!(d&(d-1))&&(pinned&d))){ok=false;break;}if(!(d&(d-1)))pinned|=d;}if(ok){ts[side].push_back(t);if(known>=0&&m==(side?known&4095:known>>12))truearm++;}}
    if(known>=0&&truearm!=2)return 4;
    // A counter per W arm keeps exact accounting even on a time cutoff.
    struct Row{long long examined=0,domain=0,arcs=0,nodes=0,mid=0,graphs=0,capped=0,passed=0;};vector<Row> cnt(ts[0].size());atomic<bool> hit{false};ofstream witness("gridHit");endtime=Time::now()+chrono::seconds(atoi(argv[1]));
    #pragma omp parallel for schedule(dynamic,1) num_threads(12)
    for(int i=0;i<(int)ts[0].size();i++){auto&w=ts[0][i];auto& row=cnt[i];Checker ch;for(int j=0;j<33;j++)ch.l.add(lefts[1][j],lefts[0][j]);for(auto&e:ts[1]){
        if(hit.load()||Time::now()>=endtime)break;row.examined++;Doms d;d.fill(whole);B occ=0,ad=0;bool ok=true;
        for(int c:active){B q=d[c]=w.d[c]&e.d[c];if(!q||(!(q&(q-1))&&(q&occ))){ok=false;break;}if(!(q&(q-1)))occ|=q;ad|=one(c);}if(!ok)continue;row.domain++;
        auto rel=compose(w.f,inverse(e.f));ch.l.init(rel,false);if(!ch.l.fix(d,ad,false))continue;row.arcs++;ch.start[0]=w.f;ch.start[1]=e.f;ch.cap=false;
        ch.nodes=ch.joins=ch.graphs=0;ch.l.init(rel,true);bool sat=ch.dfs(ch.start[0],ch.start[1],d,0,0);row.nodes+=ch.nodes;row.mid+=ch.joins;row.graphs+=ch.graphs;row.capped+=ch.cap;if(ch.cap)break;
        if(sat){row.passed++;hit=true;
            #pragma omp critical
            witness<<((w.code<<12)|e.code)<<' '<<ch.hit1<<' '<<ch.hit2<<'\n';break;}
    }}
    ofstream out("gridStatus");for(int i=0;i<(int)ts[0].size();i++){auto&r=cnt[i];out<<ts[0][i].code<<' '<<r.examined<<' '<<r.domain<<' '<<r.arcs<<' '<<r.nodes<<' '<<r.mid<<' '<<r.graphs<<' '<<r.capped<<' '<<r.passed<<'\n';}
    cout<<ts[0].size()<<' '<<ts[1].size()<<' '<<suffix.size()<<endl;
}
