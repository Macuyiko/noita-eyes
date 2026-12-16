from data import HERE
s=(HERE/'scan.cpp').read_text()
s=s.replace('int main(int argc',r'''
using Bits=uint64_t;
void gather(const vector<Edge>& E,Bits live,int remaining,set<Bits>& repairs){
    int src[83]{},dst[83]{};
    for(int i=0;i<int(E.size());i++)if((live>>i)&1){
        auto x=E[i].x,y=E[i].y;
        int a=src[x]-1,b=dst[y]-1;
        int j=a>=0 && E[a].y!=y?a:(b>=0 && E[b].x!=x?b:-1);
        if(j>=0){
            if(remaining){
                gather(E,live^(Bits(1)<<i),remaining-1,repairs);
                gather(E,live^(Bits(1)<<j),remaining-1,repairs);
            }
            return;
        }
        src[x]=dst[y]=i+1;
    }
    repairs.insert(live);
}
int main(int argc''')
s=s.replace('if(g.possible(a,b))variants[m].push_back({p,q,edges});',r'''
                int allowed[]={1,0,5}; set<Bits> repairs;
                gather(edges,(Bits(1)<<edges.size())-1,allowed[m],repairs);
                for(auto mask:repairs){
                    vector<Edge> kept;Graph partial;
                    for(int i=0;i<int(edges.size());i++)if(mask>>i&1){partial.link(edges[i]);kept.push_back(edges[i]);}
                    if(partial.possible(a,b))variants[m].push_back({p,q,kept});
                }
''')
(HERE/'joint.cpp').write_text(s)
