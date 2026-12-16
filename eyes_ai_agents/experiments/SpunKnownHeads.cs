using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;

public class SpunKnownHeads {
    const int N=83;
    static readonly UInt128 One=(UInt128)1,Full=(One<<83)-1;
    const ulong All=(1UL<<60)-1;
    static readonly ulong[] Bank=Enumerable.Range(0,3).Select(j=>((1UL<<20)-1)<<(20*j)).ToArray();
    class Perm {
        UInt128[][] chunks=new UInt128[11][];
        public Perm(int[] map) {
            for(int i=0;i<11;i++){
                var b=new UInt128[256];
                for(int s=0;s<8 && 8*i+s<N;s++)b[1<<s]=One<<map[8*i+s];
                for(int v=1;v<256;v++)b[v]|=b[v&(v-1)]|b[v&-v];
                chunks[i]=b;
            }
        }
        public UInt128 Map(UInt128 v) {
            if(v==0||v==Full)return v;
            UInt128 w=0;
            for(int i=0;v!=0;i++,v>>=8)w|=chunks[i][(byte)v];
            return w;
        }
    }
    public class Fit {
        public string Status;
        public int Nodes;
        public int[] Heads,Deck;
    }
    readonly int[][] rows;
    readonly Perm[] forward,inverse;
    readonly int[] pt,ct,labels;
    readonly int size,cap;
    readonly UInt128[] backs;
    readonly (int first,int last,int[] inner)[] returns;
    Fit fit=new Fit();
    public SpunKnownHeads(int[][] rows,int[] pt,int[] ct,int cap){
        this.rows=rows;this.pt=pt;this.ct=ct;this.cap=cap;size=pt.Max()+1;
        forward=rows.Select(r=>new Perm(r)).ToArray();
        inverse=rows.Select(r=>new Perm(Enumerable.Range(0,83).OrderBy(s=>r[s]).ToArray())).ToArray();
        labels=ct.Distinct().OrderByDescending(x=>ct.Count(y=>y==x)).ToArray();
        backs=new UInt128[ct.Length+1];
        var eq=new List<(int,int,int[])>();
        for(int t=0;t<ct.Length;t++)for(int u=t+1;u<ct.Length;u++)if(ct[t]==ct[u])
            eq.Add((t,u,pt.Skip(t+1).Take(u-t-1).Distinct().ToArray()));
        returns=eq.OrderBy(e=>e.Item2-e.Item1).ToArray();
        if(Enumerable.Range(0,60).Any(h=>rows[h/20][h]!=60+h%20))throw new Exception("landing rule");
    }
    static int Count(ulong v)=>(int)System.Numerics.BitOperations.PopCount(v);
    static int Id(ulong v)=>System.Numerics.BitOperations.TrailingZeroCount(v);
    bool ReturnSupport(ulong[] d){
        var cls=new int[size];
        foreach(var e in returns){
            int free=0;
            foreach(int l in e.inner){
                if(d[l]==0)return false;
                int j=Id(d[l])/20;
                cls[l]=(d[l]&~Bank[j])==0?j:-1;
                if(cls[l]<0)free++;
            }
            if(free>2)continue;
            var support=new ulong[size];
            int a=pt[e.first],b=pt[e.last];
            int[] unknown=e.inner.Where(l=>cls[l]<0).ToArray();
            bool aInner=e.inner.Contains(a),bInner=e.inner.Contains(b);
            void Enumerate(int k){
                if(k<unknown.Length){
                    int l=unknown[k];
                    for(int j=0;j<3;j++)if((d[l]&Bank[j])!=0){
                        cls[l]=j;Enumerate(k+1);
                    }
                    return;
                }
                ulong da=d[a]&(aInner?Bank[cls[a]]:All),db=d[b]&(bInner?Bank[cls[b]]:All);
                bool ok=false;
                for(int r=0;r<20;r++){
                    ulong starts=da&((1UL|1UL<<20|1UL<<40)<<r);
                    if(starts==0)continue;
                    int s=60+r;
                    for(int t=e.first+1;t<e.last;t++)s=rows[cls[pt[t]]][s];
                    if(s>=60 || (db&(1UL<<s))==0)continue;
                    starts &= a==b?(1UL<<s):~(1UL<<s);
                    if(starts==0)continue;
                    support[a]|=starts;support[b]|=1UL<<s;ok=true;
                }
                if(ok)foreach(int l in e.inner)if(l!=a && l!=b)support[l]|=Bank[cls[l]];
            }
            Enumerate(0);
            d[a]&=support[a];d[b]&=support[b];
            if(d[a]==0 || d[b]==0)return false;
            foreach(int l in e.inner){d[l]&=support[l];if(d[l]==0)return false;}
        }
        return true;
    }
    bool Propagate(ulong[] d) {
        while(true){
            var old=(ulong[])d.Clone();
            if(!ReturnSupport(d))return false;
            ulong pinned=0;
            foreach(ulong v in d){
                if(v==0)return false;
                if((v&(v-1))==0){if((pinned&v)!=0)return false;pinned|=v;}
            }
            for(int l=0;l<size;l++)if(Count(d[l])>1)d[l]&=~pinned;
            foreach(int x in labels){
                backs[ct.Length]=Full;
                for(int t=ct.Length-1;t>=0;t--){
                    UInt128 b=0;
                    for(int j=0;j<3;j++){
                        ulong choices=d[pt[t]]&Bank[j];
                        if(choices==0)continue;
                        var q=inverse[j].Map(backs[t+1]);
                        if(ct[t]==x)q&=choices;
                        else if((choices&(choices-1))==0)q&=~(UInt128)choices;
                        b|=q;
                    }
                    if(b==0)return false;
                    backs[t]=b;
                }
                UInt128 positions=backs[0];
                for(int t=0;t<ct.Length;t++){
                    UInt128 dest=0;
                    ulong allowed=0;
                    for(int j=0;j<3;j++){
                        ulong h=d[pt[t]]&Bank[j];
                        if(h==0)continue;
                        UInt128 s=positions&inverse[j].Map(backs[t+1]);
                        if(ct[t]==x){s&=h;h=(ulong)s;}
                        else{
                            if((h&(h-1))==0)s&=~(UInt128)h;
                            if(s!=0 && (s&(s-1))==0)h&=~(ulong)s;
                        }
                        if(s!=0 && h!=0){allowed|=h;dest|=forward[j].Map(s);}
                    }
                    if(allowed==0)return false;
                    d[pt[t]]&=allowed;positions=dest;
                }
            }
            if(old.SequenceEqual(d))return true;
        }
    }
    bool Finish(int[] hd){
        int[] state=Enumerable.Range(0,N).ToArray();
        int[] entry=Enumerable.Repeat(-1,N).ToArray(),slots=Enumerable.Repeat(-1,N).ToArray();
        for(int t=0;t<ct.Length;t++){
            int h=hd[pt[t]],s=state[h],x=ct[t];
            if((entry[s]>=0 && entry[s]!=x)||(slots[x]>=0 && slots[x]!=s))return false;
            entry[s]=x;slots[x]=s;
            var next=new int[N];
            for(int i=0;i<N;i++)next[rows[h/20][i]]=state[i];
            state=next;
        }
        var spare=new Queue<int>(Enumerable.Range(0,N).Where(x=>slots[x]<0));
        for(int s=0;s<N;s++)if(entry[s]<0)entry[s]=spare.Dequeue();
        fit.Heads=hd;fit.Deck=entry;return true;
    }
    // With all classes known, inverse slot charts are known at every cell.
    // A letter's at most twenty head values each imply ALL its ciphertext
    // assignments. Reject inconsistent options and join the lists exactly.
    bool FixedClasses(ulong[] d){
        var inv=Enumerable.Range(0,N).ToArray();
        var charts=new int[ct.Length][];
        for(int t=0;t<ct.Length;t++){
            charts[t]=inv;var next=new int[N];
            var row=rows[Id(d[pt[t]])/20];
            for(int i=0;i<N;i++)next[row[i]]=inv[i];
            inv=next;
        }
        var options=new List<(int head,int[] map)>[size];
        for(int l=0;l<size;l++){
            options[l]=new List<(int,int[])>();
            for(ulong v=d[l];v!=0;v&=v-1){
                int h=Id(v);var seen=new int[83];Array.Fill(seen,-1);
                var owner=new int[83];Array.Fill(owner,-1);bool ok=true;
                for(int t=0;t<ct.Length;t++)if(pt[t]==l){
                    int x=ct[t],s=charts[t][h];
                    if((seen[x]>=0 && seen[x]!=s)||(owner[s]>=0 && owner[s]!=x)){ok=false;break;}
                    seen[x]=s;owner[s]=x;
                }
                if(ok)options[l].Add((h,seen));
            }
            if(options[l].Count==0)return false;
        }
        var order=Enumerable.Range(0,size).OrderBy(l=>options[l].Count).ToArray();
        var heads=new int[size];
        bool Join(int k,ulong used,int[] slots,int[] owners){
            if(++fit.Nodes>cap)return false;
            if(k==size)return Finish(heads);
            int l=order[k];
            foreach(var o in options[l]){
                if((used&(1UL<<o.head))!=0)continue;
                var q=(int[])slots.Clone();var e=(int[])owners.Clone();bool ok=true;
                for(int x=0;x<83;x++)if(o.map[x]>=0){
                    int s=o.map[x];
                    if((q[x]>=0 && q[x]!=s)||(e[s]>=0 && e[s]!=x)){ok=false;break;}
                    q[x]=s;e[s]=x;
                }
                if(ok){heads[l]=o.head;if(Join(k+1,used|(1UL<<o.head),q,e))return true;}
                if(fit.Nodes>cap)break;
            }
            return false;
        }
        return Join(0,0,Enumerable.Repeat(-1,83).ToArray(),Enumerable.Repeat(-1,83).ToArray());
    }
    bool Visit(ulong[] domains){
        if(++fit.Nodes>cap || !Propagate(domains))return false;
        int best=-1,score=-1;
        for(int i=0;i<size;i++){
            int banks=Bank.Count(m=>(domains[i]&m)!=0);
            if(banks>1){
                int z=pt.Count(v=>v==i)*20-(banks-2)*5;
                if(z>score){best=i;score=z;}
            }
        }
        if(best<0)return FixedClasses(domains);
        foreach(ulong bank in Bank){
            ulong v=domains[best]&bank;
            if(v==0)continue;
            var child=(ulong[])domains.Clone();child[best]=v;
            if(Visit(child))return true;
            if(fit.Nodes>cap)break;
        }
        return false;
    }
    public Fit Solve(){
        var d=Enumerable.Repeat(All,size).ToArray();
        bool sat=Visit(d);
        fit.Status=sat?"SAT":fit.Nodes>cap?"UNKNOWN":"NO";return fit;
    }
    public static Fit[] Batch(int[][] rows,int[][] texts,int[][] cts,int[] caps){
        var result=new Fit[texts.Length];
        Parallel.For(0,texts.Length,new ParallelOptions{MaxDegreeOfParallelism=12},i=>{
            result[i]=new SpunKnownHeads(rows,texts[i],cts[i],caps[i]).Solve();
        });
        return result;
    }
}
