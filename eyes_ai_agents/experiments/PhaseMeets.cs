using System;
using System.Collections.Generic;

public static class PhaseMeets {
    public class Result {
        public int Lower, Nodes;
        public bool Exact;
        public int[][] Marks;
    }
    // A group contains at most seven panels: eight bits per next index, then wait flags.
    static ulong Key(int[] ix,int waits){
        ulong k=(ulong)waits;
        foreach(int i in ix) k=(k<<8)|(uint)i;
        return k;
    }
    static void Unpack(ulong k,int[] ix,out int waits){
        for(int p=ix.Length-1;p>=0;p--){ix[p]=(int)(k&255);k>>=8;}
        waits=(int)k;
    }
    public static Result Solve(int[][] rows,int cap,bool trace) {
        int n=rows.Length;
        var dist=new Dictionary<ulong,int>();
        var prev=new Dictionary<ulong,(ulong parent,int marked)>();
        var pq=new PriorityQueue<ulong,int>();
        dist[0]=0;pq.Enqueue(0,0);
        int nodes=0;
        while(pq.TryDequeue(out ulong key,out int cost)){
            if(dist[key]!=cost)continue;
            int[] ix=new int[n];Unpack(key,ix,out int wait);
            int remaining=0;bool conflict=false;
            var groups=new Dictionary<int,int>();
            var prior=new HashSet<int>();
            for(int p=0;p<n;p++){
                if(ix[p]>=rows[p].Length)continue;
                remaining++;
                if((wait&(1<<p))!=0)continue;
                if(ix[p]>0)prior.Add(rows[p][ix[p]-1]);
                int label=rows[p][ix[p]];
                groups.TryGetValue(label,out int group);groups[label]=group|(1<<p);
            }
            foreach(int label in groups.Keys) if(prior.Contains(label)){conflict=true;break;}
            if(conflict)continue;
            if(remaining<=1){
                var marks=new List<int>[n];for(int p=0;p<n;p++)marks[p]=new List<int>();
                while(trace && key!=0){
                    var edge=prev[key];
                    Unpack(edge.parent,ix,out wait);
                    for(int p=0;p<n;p++) if((edge.marked&(1<<p))!=0)marks[p].Add(ix[p]);
                    key=edge.parent;
                }
                varout(marks,out int[][] recorded);
                return new Result{Lower=cost,Exact=true,Nodes=nodes,Marks=recorded};
            }
            if(++nodes>cap)return new Result{Lower=cost,Exact=false,Nodes=nodes};
            var choices=new List<int>(groups.Values); choices.Insert(0,0);
            foreach(int marked in choices){
                int[] next=(int[])ix.Clone();
                int delayed=0,live=0;
                for(int p=0;p<n;p++) {
                    if(next[p]>=rows[p].Length)continue;
                    if((wait&(1<<p))==0)next[p]++;
                    if(next[p]<rows[p].Length){
                        live|=1<<p;
                        if((marked&(1<<p))!=0)delayed|=1<<p;
                    }
                }
                if(live==delayed)delayed=0;
                int add=System.Numerics.BitOperations.PopCount((uint)marked);
                ulong child=Key(next,delayed);
                if(dist.TryGetValue(child,out int old) && old<=cost+add)continue;
                dist[child]=cost+add;
                if(trace)prev[child]=(key,marked);
                pq.Enqueue(child,cost+add);
            }
        }
        return new Result{Lower=int.MaxValue,Exact=true,Nodes=nodes};
    }
    static void varout(List<int>[] marks,out int[][] result){
        result=new int[marks.Length][];
        for(int p=0;p<marks.Length;p++){marks[p].Reverse();result[p]=marks[p].ToArray();}
    }
}
