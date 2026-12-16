using System;
using System.Linq;
using System.Collections.Generic;
using System.Threading.Tasks;

public static class JointClock60 {
    const int N = 83;
    static readonly UInt128 One = (UInt128)1;
    static readonly UInt128 Full = (One << N) - 1;
    static UInt128 Rot(UInt128 m, int d) {
        return ((m << d) | (m >> (N-d))) & Full;
    }
    static UInt128 Heads(int a, int gap, int stride) {
        UInt128 h = 0;
        for (int j=0;j<N;j++) {
            int p = (j*stride)%N;
            if (p<a || (p>=a+gap && p<60+gap)) h |= One<<j;
        }
        return h;
    }
    public class Result {
        public int A,Gap,Stride,States,Depth;
        public string Status;
        public int[] Phases,Deck;
    }
    class Solver {
        readonly int[][] rows;
        readonly int cap;
        readonly Result result;
        readonly UInt128 head;
        readonly UInt128[][] offsets,stack;
        readonly int[][] order;
        readonly int[] phases;
        public Solver(int[][] panels,int cap,Result r) {
            rows=panels; this.cap=cap; result=r;
            head=Heads(r.A,r.Gap,r.Stride);
            offsets=new UInt128[rows.Length][];
            stack=new UInt128[rows.Length+1][];
            order=new int[rows.Length][];
            phases=new int[rows.Length];
            stack[0]=Enumerable.Repeat(Full,N).ToArray();
        }
        bool Match(int x,UInt128[] dom,int[] owner,bool[] seen) {
            UInt128 choices=dom[x];
            while (choices!=0) {
                int j=(int)UInt128.TrailingZeroCount(choices);
                choices &= choices-1;
                if (seen[j]) continue;
                seen[j]=true;
                if (owner[j]<0 || Match(owner[j],dom,owner,seen)) {
                    owner[j]=x; return true;
                }
            }
            return false;
        }
        bool Visit(int i) {
            if (++result.States>cap) { result.Status="UNKNOWN"; return true; }
            result.Depth=Math.Max(result.Depth,i);
            if (i==rows.Length) {
                var owner=Enumerable.Repeat(-1,N).ToArray();
                var dom=stack[i];
                foreach (int x in Enumerable.Range(0,N).OrderBy(x=>UInt128.PopCount(dom[x])))
                    if (!Match(x,dom,owner,new bool[N])) return false;
                result.Deck=owner; result.Phases=(int[])phases.Clone();
                for(int p=0;p<rows.Length;p++)
                    for(int t=1;t<rows[p].Length;t++) {
                        int j=(Array.IndexOf(owner,rows[p][t])-phases[p]-t+3*N)%N;
                        if ((head & (One<<j))==0) throw new Exception("Replay failed");
                    }
                result.Status="SAT"; return true;
            }
            var old=stack[i]; var next=stack[i+1]; var allowed=offsets[i];
            for (int d=0;d<(i==0?1:N);d++) {
                bool ok=true;
                foreach(int x in order[i]) {
                    next[x]=old[x]&allowed[d*N+x];
                    if(next[x]==0) { ok=false; break; }
                }
                if(ok) { phases[i]=d; if(Visit(i+1)) return true; }
            }
            return false;
        }
        public void Run() {
            int[] accumulated=new int[N];
            var rotated=Enumerable.Range(0,N).Select(t=>Rot(head,t)).ToArray();
            for(int i=0;i<rows.Length;i++) {
                var basis=Enumerable.Repeat(Full,N).ToArray();
                for(int t=1;t<rows[i].Length;t++) basis[rows[i][t]] &= rotated[t%N];
                if(basis.Any(v=>v==0)) { result.Status="EMPTY"; return; }
                for(int x=0;x<N;x++) accumulated[x] += (int)UInt128.PopCount(basis[x])-N;
                order[i]=Enumerable.Range(0,N).OrderBy(x=>accumulated[x]).ToArray();
                var table=new UInt128[N*N];
                for(int d=0;d<N;d++) for(int x=0;x<N;x++) table[d*N+x]=Rot(basis[x],d);
                offsets[i]=table; stack[i+1]=new UInt128[N];
            }
            result.Status="NO"; Visit(0);
        }
    }
    public static Result Check(int[][] panels,int a,int gap,int s,int cap) {
        var r=new Result {A=a,Gap=gap,Stride=s};
        new Solver(panels,cap,r).Run(); return r;
    }
    public static Result[] Census(int[][] panels,int cap,int workers,int maxBlock) {
        var keys=new List<int[]>(); var seen=new HashSet<UInt128>();
        for(int a=0;a<=maxBlock;a++) for(int g=(a==0?0:1);g<=(a==0?0:22);g++)
            for(int s=1;s<N;s++) {
                UInt128 h=Heads(a,g,s), best=h;
                for(int d=1;d<N;d++) best=UInt128.Min(best,Rot(h,d));
                if(seen.Add(best)) keys.Add(new[]{a,g,s});
            }
        var results=new Result[keys.Count];
        Parallel.For(0,keys.Count,new ParallelOptions {MaxDegreeOfParallelism=workers},i=>{
            var k=keys[i]; results[i]=Check(panels,k[0],k[1],k[2],cap);
        });
        return results;
    }
}
