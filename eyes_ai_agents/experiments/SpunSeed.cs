using System;
using System.Linq;
using System.Threading.Tasks;

public static class SpunSeed {
    class Generator {
        readonly uint[] state=new uint[31];
        int f,r;
        public void Seed(int seed) {
            long x=seed==0?1:seed;
            for(int i=0;i<31;i++) {
                state[i]=(uint)x;
                x=x*16807%2147483647;
            }
            f=3;r=0;
            for(int i=0;i<310;i++)Next();
        }
        public uint Next() {
            uint x=unchecked(state[f]+state[r]);state[f]=x;
            if(++f==31)f=0;
            if(++r==31)r=0;
            return x>>1;
        }
    }
    public class Report {
        public long[] Candidates=new long[4], PrefixEight=new long[4], Nine=new long[4];
        public int[] MaxPrefix=new int[4], BestSeed=new int[4];
    }
    static int Prefix(int[][] data,int[][] rows,int[] positions,int start) {
        // Check the eight exposed fit panels in time order; return number
        // of whole time steps jointly readable. Boundary 200 means all pass.
        // Update the 83-slot permutation of positions lazily for longer runs.
        for(int p=0;p<8;p++)if(positions[data[p][start]]>=60)return 0;
        int best=200;
        Span<int> hist=stackalloc int[150];
        for(int p=0;p<8;p++) {
            var panel=data[p];
            for(int t=0;t<Math.Min(best,panel.Length-start);t++) {
                int slot=positions[panel[t+start]];
                for(int u=0;u<t;u++)slot=rows[hist[u]][slot];
                if(slot>=60){best=t;break;}
                hist[t]=slot/20;
            }
        }
        return best;
    }
    static bool Replay(int[] panel,int[][] rows,int[] positions,int start) {
        int[] q=(int[])positions.Clone();
        for(int t=start;t<panel.Length;t++) {
            int s=q[panel[t]];if(s>=60)return false;
            var row=rows[s/20];
            for(int i=0;i<83;i++) q[i]=row[q[i]];
        }
        return true;
    }
    public static Report Scan(int[][] data,int[][] rows,int begin,int end) {
        if(data.Length!=9 || data.Any(p=>p.Length>150))throw new Exception("shape");
        var test=new Generator();test.Seed(1);
        if(test.Next()!=1804289383 || test.Next()!=846930886)throw new Exception("generator");
        var report=new Report();
        Parallel.For(0,12,thread=>{
            var local=new Report();
            var gen=new Generator();var deck=new int[83];var inverse=new int[83];
            for(int seed=begin+thread;seed<end;seed+=12) {
                gen.Seed(seed);
                for(int i=0;i<83;i++)deck[i]=i;
                for(int i=82;i>0;i--) {
                    int j=(int)(gen.Next()%(i+1));
                    int temp=deck[i];deck[i]=deck[j];deck[j]=temp;
                }
                for(int i=0;i<83;i++)inverse[deck[i]]=i;
                for(int m=0;m<4;m++) {
                    var q=m<2?inverse:deck;
                    int start=m%2;
                    int depth=Prefix(data,rows,q,start);
                    local.Candidates[m]++;
                    if(depth>local.MaxPrefix[m]||(depth==local.MaxPrefix[m]&&seed<local.BestSeed[m])) {
                        local.MaxPrefix[m]=depth;local.BestSeed[m]=seed;
                    }
                    if(depth==200) {
                        local.PrefixEight[m]++;
                        if(Replay(data[8],rows,q,start))local.Nine[m]++;
                    }
                }
            }
            lock(report)for(int m=0;m<4;m++){
                report.Candidates[m]+=local.Candidates[m];report.PrefixEight[m]+=local.PrefixEight[m];
                report.Nine[m]+=local.Nine[m];
                if(local.MaxPrefix[m]>report.MaxPrefix[m]||(local.MaxPrefix[m]==report.MaxPrefix[m]&&local.BestSeed[m]<report.BestSeed[m])){
                    report.MaxPrefix[m]=local.MaxPrefix[m];report.BestSeed[m]=local.BestSeed[m];
                }
            }
        });
        return report;
    }
}
