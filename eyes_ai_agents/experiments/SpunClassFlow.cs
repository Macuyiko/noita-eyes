using System;
using System.Linq;
using System.Collections.Generic;

public class SpunClassFlow {
    const int N=83;
    static readonly UInt128 One=(UInt128)1,Full=(One<<N)-1;
    static readonly UInt128[] Heads=Enumerable.Range(0,3).Select(j=>((One<<20)-1)<<(20*j)).ToArray();
    class Node {
        public int Label,Parent;
        public List<int> Kids=new List<int>();
    }
    class Map {
        UInt128[][] table=new UInt128[11][];
        public Map(int[] row) {
            for(int i=0;i<11;i++) {
                var b=new UInt128[256];
                for(int s=0;s<8 && 8*i+s<N;s++)b[1<<s]=One<<row[8*i+s];
                for(int v=1;v<256;v++)b[v]|=b[v&(v-1)]|b[v&-v];
                table[i]=b;
            }
        }
        public UInt128 Apply(UInt128 v) {
            if(v==Full || v==0)return v;
            UInt128 w=0;
            for(int i=0;v!=0;i++,v>>=8)w|=table[i][(byte)v];
            return w;
        }
    }
    public class Report {
        public int Passes;
        public bool Consistent;
        public int[][] Masks;
        public string[][] HeadsAtRead;
        public int[] RootSizes;
    }
    public static Report Run(int[][] rows,int[][] data,int start) {
        var nodes=new List<Node>{new Node()};
        var paths=new List<int[]>();
        foreach(var panel in data) {
            var path=new List<int>();int p=0;
            foreach(int x in panel.Skip(start)) {
                int k=nodes[p].Kids.Find(i=>nodes[i].Label==x);
                if(k==0){k=nodes.Count;nodes.Add(new Node{Label=x,Parent=p});nodes[p].Kids.Add(k);}
                p=k;path.Add(k);
            }
            paths.Add(path.ToArray());
        }
        int n=nodes.Count;
        var forward=rows.Select(r=>new Map(r)).ToArray();
        var inverse=rows.Select(r=>new Map(Enumerable.Range(0,N).OrderBy(i=>r[i]).ToArray())).ToArray();
        var allowed=nodes.Select(v=>v.Parent==0?7:511).ToArray();
        var roots=Enumerable.Repeat(Full,N).ToArray();
        var back=new UInt128[3*n];var before=new UInt128[3*n];var front=new UInt128[3*n];
        int pass=0;var headsAtRead=new UInt128[n];
        while(true){
            Array.Clear(headsAtRead);
            pass++;var reduced=(int[])allowed.Clone();var old=(UInt128[])roots.Clone();
            for(int x=0;x<N;x++){
                for(int i=n-1;i>=1;i--){
                    var node=nodes[i];int b=3*i;
                    for(int j=0;j<3;j++){
                        UInt128 dest=Full;
                        foreach(int child in node.Kids)dest&=before[3*child+j];
                        back[b+j]=inverse[j].Apply(dest)&(node.Label==x?Heads[j]:Full);
                    }
                    for(int prev=0;prev<3;prev++){
                        UInt128 ok=0;int m=allowed[i]>>(3*prev);
                        for(int j=0;j<3;j++)if((m&(1<<j))!=0)ok|=back[b+j];
                        before[b+prev]=ok;
                    }
                }
                foreach(int child in nodes[0].Kids)roots[x]&=before[3*child];
                foreach(int child in nodes[0].Kids){
                    front[3*child]=roots[x];front[3*child+1]=front[3*child+2]=0;
                }
                for(int i=1;i<n;i++){
                    var node=nodes[i];int b=3*i,supported=0;
                    for(int j=0;j<3;j++){
                        UInt128 src=0;
                        for(int prev=0;prev<3;prev++){
                            int bit=1<<(3*prev+j);if((allowed[i]&bit)==0)continue;
                            UInt128 s=front[b+prev]&back[b+j];
                            if(s!=0){supported|=bit;src|=s;if(node.Label==x)headsAtRead[i]|=s;}
                        }
                        var dest=forward[j].Apply(src);
                        foreach(int child in node.Kids)front[3*child+j]=dest;
                    }
                    reduced[i]&=supported;
                }
            }
            if(roots.Any(v=>v==0)||reduced.Skip(1).Any(m=>m==0))
                return new Report {Consistent=false,Passes=pass};
            // All-different: find one matching, then retain edges on its
            // alternating cycles. These are precisely the feasible edges.
            int[] owner=Enumerable.Repeat(-1,N).ToArray();
            bool Aug(int x,ref UInt128 seen){
                UInt128 opts=roots[x]&~seen;
                while(opts!=0){
                    int s=(int)UInt128.TrailingZeroCount(opts);seen|=One<<s;
                    if(owner[s]<0||Aug(owner[s],ref seen)){owner[s]=x;return true;}
                    opts&=~seen;
                }
                return false;
            }
            foreach(int x in Enumerable.Range(0,N).OrderBy(x=>UInt128.PopCount(roots[x]))){
                UInt128 seen=0;if(!Aug(x,ref seen))return new Report{Consistent=false,Passes=pass};
            }
            var reach=new UInt128[N];
            for(int x=0;x<N;x++)for(int s=0;s<N;s++)
                if((roots[x]&(One<<s))!=0)reach[x]|=One<<owner[s];
            for(int k=0;k<N;k++)for(int x=0;x<N;x++)
                if((reach[x]&(One<<k))!=0)reach[x]|=reach[k];
            for(int x=0;x<N;x++)for(int s=0;s<N;s++)
                if((reach[owner[s]]&(One<<x))==0)roots[x]&=~(One<<s);
            bool done=allowed.SequenceEqual(reduced)&&old.SequenceEqual(roots);
            allowed=reduced;if(done)break;
        }
        return new Report {Consistent=true,Passes=pass,RootSizes=roots.Select(v=>(int)UInt128.PopCount(v)).ToArray(),
                           Masks=paths.Select(p=>p.Select(i=>allowed[i]).ToArray()).ToArray(),
                           HeadsAtRead=paths.Select(p=>p.Select(i=>headsAtRead[i].ToString()).ToArray()).ToArray()};
    }
}
