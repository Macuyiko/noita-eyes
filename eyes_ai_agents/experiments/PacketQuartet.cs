using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using System.Numerics;
using System.Threading.Tasks;

public static class PacketQuartet {
    public static int[] Find(string path) {
        UInt128[] groups=File.ReadAllLines(path).Select(s=>UInt128.Parse(s)).ToArray();
        int n=groups.Length,words=(n+63)/64;
        var allowed=Enumerable.Range(0,83).Select(_=>Enumerable.Repeat(ulong.MaxValue,words).ToArray()).ToArray();
        for(int i=0;i<n;i++) {
            UInt128 m=groups[i];
            while(m!=0) {
                int x=(int)UInt128.TrailingZeroCount(m);m&=m-1;
                allowed[x][i/64]&=~(1UL<<(i%64));
            }
        }
        var next=new int[n][];
        Parallel.For(0,n,new ParallelOptions{MaxDegreeOfParallelism=12},i=>{
            var viable=new ulong[words]; Array.Fill(viable,ulong.MaxValue);
            int begin=i/64;
            viable[begin]=i%64==63?0:ulong.MaxValue<<((i%64)+1);
            UInt128 m=groups[i];
            while(m!=0) {
                int x=(int)UInt128.TrailingZeroCount(m); m&=m-1;
                var a=allowed[x];
                for(int w=begin;w<words;w++)viable[w]&=a[w];
            }
            List<int> adj=new List<int>();
            for(int w=begin;w<words;w++) {
                ulong v=viable[w];
                while(v!=0) {
                    int j=w*64+BitOperations.TrailingZeroCount(v);v&=v-1;
                    if(j<n)adj.Add(j);
                }
            }
            next[i]=adj.ToArray();
        });
        int[] witness=null;
        Parallel.For(0,n,new ParallelOptions{MaxDegreeOfParallelism=12},(i,loop)=>{
            var later=next[i];
            for(int b=0;b<later.Length;b++) {
                int j=later[b]; UInt128 pair=groups[i]|groups[j];
                int[] options=next[j];
                for(int k=0;k<options.Length;k++) {
                    int x=options[k];
                    if((pair&groups[x])!=0)continue;
                    foreach(int y in next[x]) if((pair&groups[y])==0) {
                        System.Threading.Interlocked.CompareExchange(ref witness,new[]{i,j,x,y},null);
                        loop.Stop(); return;
                    }
                }
            }
        });
        return witness??Array.Empty<int>();
    }
}
