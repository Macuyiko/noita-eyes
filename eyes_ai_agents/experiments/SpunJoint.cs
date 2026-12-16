using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;

public class SpunJoint {
    const int N=83;
    static readonly UInt128 One=(UInt128)1, Full=(One<<N)-1;
    class Node {
        public int Label,Depth,Forced=-1,Prev=-1;
        public List<Node> Kids=new List<Node>();
        public int[] Chart=new int[N];
        public UInt128[] Banks=new UInt128[3];
    }
    public class Fit {
        public string Status;
        public int Visits,MaxNodes,BestMin,BestSum;
        public int[] Deck,Replay;
    }
    readonly int[][] rows,panels;
    readonly int start,cap,width;
    readonly bool persistent;
    readonly Random rng;
    readonly UInt128[] domain=Enumerable.Repeat(Full,N).ToArray();
    readonly int[] owner=Enumerable.Range(0,N).ToArray(), position=new int[N];
    readonly List<Node> front=new List<Node>();
    readonly Fit result=new Fit {Status="NO",BestMin=-1};
    int total;
    bool capped;

    SpunJoint(int[][] r,int[][] data,int offset,int width,int budget,int seed,int[] incumbent=null,int keep=0,bool prior=false) {
        rows=r;panels=data;start=offset;cap=budget;this.width=width;rng=new Random(seed);persistent=prior;
        for(int i=N-1;i>0;i--) {
            int j=rng.Next(i+1);(owner[i],owner[j])=(owner[j],owner[i]);
        }
        for(int i=0;i<N;i++)position[owner[i]]=i;
        var root=new Node();
        foreach(var panel in data) {
            var n=root;
            int[] ranks=null;
            if(incumbent!=null) {
                ranks=new int[N];
                for(int s=0;s<N;s++)ranks[incumbent[s]]=s;
            }
            for(int t=start;t<Math.Min(start+width,panel.Length);t++) {
                int x=panel[t];
                var child=n.Kids.Find(v=>v.Label==x);
                if(child==null) {
                    child=new Node{Label=x,Depth=n.Depth+1};n.Kids.Add(child);total++;
                }
                if(ranks!=null && t-start<keep){
                    int slot=ranks[x];
                    if(slot>=60)ranks=null;
                    else {
                        child.Forced=slot/20;
                        var row=rows[child.Forced];
                        for(int z=0;z<N;z++)ranks[z]=row[ranks[z]];
                    }
                }
                n=child;
            }
        }
        foreach(var n in root.Kids) {
            for(int i=0;i<N;i++)n.Chart[i]=i;
            Banks(n);front.Add(n);
        }
    }
    static void Banks(Node n) {
        Array.Clear(n.Banks);
        for(int i=0;i<60;i++)n.Banks[i/20]|=One<<n.Chart[i];
    }
    bool Augment(int x,ref UInt128 seen) {
        UInt128 avail=domain[x]&~seen;
        while(avail!=0) {
            int i=(int)UInt128.TrailingZeroCount(avail);
            seen|=One<<i;
            if(owner[i]<0 || Augment(owner[i],ref seen)) {
                owner[i]=x;position[x]=i;return true;
            }
            avail &= ~seen;
        }
        return false;
    }
    bool Repair(int x) {
        int i=position[x];
        if((domain[x]&(One<<i))!=0)return true;
        owner[i]=-1;UInt128 seen=0;
        if(Augment(x,ref seen))return true;
        owner[i]=x;return false;
    }
    void Evaluate() {
        var lengths=new int[panels.Length];
        for(int p=0;p<panels.Length;p++) {
            var rank=(int[])position.Clone();
            for(int t=start;t<Math.Min(start+width,panels[p].Length);t++) {
                int slot=rank[panels[p][t]];
                if(slot>=60)break;
                var row=rows[slot/20];
                for(int x=0;x<N;x++)rank[x]=row[rank[x]];
                lengths[p]++;
            }
        }
        int m=lengths.Min(),sum=lengths.Sum();
        if(m>result.BestMin || (m==result.BestMin && sum>result.BestSum)) {
            result.BestMin=m;result.BestSum=sum;result.Deck=(int[])owner.Clone();result.Replay=lengths;
        }
    }
    bool Visit(int count) {
        if(++result.Visits>cap){capped=true;return false;}
        if(count>result.MaxNodes || count==0 || result.Visits%512==0) {
            result.MaxNodes=Math.Max(result.MaxNodes,count);Evaluate();
        }
        if(count==total){
            // Return precisely the successful chart (unequal panel lengths
            // can make an incidental prefix score a poor ranking at full width).
            result.BestMin=-1;Evaluate();return true;
        }
        int chosen=0;long priority=long.MaxValue;
        for(int i=0;i<front.Count;i++) {
            var n=front[i];var d=domain[n.Label];
            int k=0;
            for(int j=0;j<3;j++)
                if((n.Forced<0 || n.Forced==j) && (n.Banks[j]&d)!=0)k++;
            if(k==0)return false;
            long score=k*100000L+n.Depth*200+(int)UInt128.PopCount(d);
            if(score<priority){priority=score;chosen=i;}
        }
        var u=front[chosen];front.RemoveAt(chosen);
        int oldSize=front.Count,x0=u.Label;
        UInt128 old=domain[x0];
        int first=rng.Next(3),step=1+rng.Next(2);
        if(persistent && u.Prev>=0)first=rng.Next(10)<8?u.Prev:(u.Prev+step)%3;
        for(int alt=0;alt<3;alt++) {
            int j=(first+step*alt)%3;
            if(u.Forced>=0 && j!=u.Forced)continue;
            domain[x0]=old&u.Banks[j];
            if(domain[x0]!=0 && Repair(x0)) {
                foreach(var child in u.Kids) {
                    child.Prev=j;
                    for(int s=0;s<N;s++)child.Chart[rows[j][s]]=u.Chart[s];
                    Banks(child);front.Add(child);
                }
                if(Visit(count+1))return true;
                front.RemoveRange(oldSize,front.Count-oldSize);
            }
            domain[x0]=old;
            if(capped)break;
        }
        front.Insert(chosen,u);return false;
    }
    public static Fit Solve(int[][] rows,int[][] data,int start,int width,int cap,int seed) {
        var solver=new SpunJoint(rows,data,start,width,cap,seed);
        bool sat=solver.Visit(0);
        solver.result.Status=sat?"SAT":solver.capped?"UNKNOWN":"NO";
        return solver.result;
    }
    public static Fit Portfolio(int[][] rows,int[][] data,int start,int cap,int firstSeed,int[] cuts,bool prior) {
        Fit best=null;int visits=0;
        for(int epoch=0;epoch<cuts.Length;epoch++){
            int[] frozen=best?.Deck;
            int keep=epoch==0?0:Math.Max(0,best.BestMin-cuts[epoch]);
            var fits=new Fit[24];
            Parallel.For(0,24,new ParallelOptions{MaxDegreeOfParallelism=12},i=>{
                var s=new SpunJoint(rows,data,start,150,cap,firstSeed+24*epoch+i,
                                    i<6?null:frozen,i<6?0:keep,prior);
                bool ok=s.Visit(0);
                s.result.Status=ok?"SAT":s.capped?"UNKNOWN":"NO";
                fits[i]=s.result;
            });
            foreach(var f in fits){
                visits+=f.Visits;
                if(best==null || f.BestMin>best.BestMin ||
                   (f.BestMin==best.BestMin && f.BestSum>best.BestSum))best=f;
            }
            if(best.Status=="SAT")break;
        }
        // A NO from a locally frozen prefix concerns only that neighborhood.
        // The portfolio is a witness search; it makes no full-key exclusion.
        if(best.Status!="SAT")best.Status="UNKNOWN";
        best.Visits=visits;
        return best;
    }
}
