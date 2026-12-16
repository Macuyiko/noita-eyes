using System.Numerics;
using System.Text.Json;
using B = System.UInt128;

class RootScan
{
    const int N=83;
    static readonly B Full=((B)1<<N)-1;
    static B Bit(int p)=>(B)1<<p;
    static B Rot(B x,int d) { d=(d%N+N)%N; return ((x<<d)|(x>>(N-d)))&Full; }
    static int Low(B x) => (ulong)x!=0 ? BitOperations.TrailingZeroCount((ulong)x) : 64+BitOperations.TrailingZeroCount((ulong)(x>>64));
    static int Pop(B x)=>BitOperations.PopCount((ulong)x)+BitOperations.PopCount((ulong)(x>>64));

    record Panel(int[] Word,B[] Seen,int[] Limit);
    static Panel Prepare(int[] word)
    {
        B[] seen=new B[word.Length];int[] limit=new int[word.Length],counts=new int[N];
        B prior=0;int halves=0;
        for(int t=0;t<word.Length;t++){
            seen[t]=prior;limit[t]=halves;int c=word[t];prior|=Bit(c);
            if((++counts[c]&1)==0)halves++;
        }
        return new Panel(word,seen,limit);
    }

    static bool Match(B[] domains)
    {
        int[] owner=Enumerable.Repeat(-1,N).ToArray();B visited=0;
        bool Add(int slot){
            B candidates=domains[slot]&~visited;
            while(candidates!=0){
                int c=Low(candidates);visited|=Bit(c);
                if(owner[c]<0||Add(owner[c])){owner[c]=slot;return true;}
                candidates&=~visited;
            }
            return false;
        }
        foreach(int slot in Enumerable.Range(0,N).OrderBy(i=>Pop(domains[i]))){
            visited=0;if(!Add(slot))return false;
        }
        return true;
    }

    static string Check(Panel[] panels,int d,int s,int k)
    {
        B h=Bit(k)-1,passive=Rot(h,d);
        B[] byCard=Enumerable.Repeat(Full,N).ToArray();
        // pred[x,j] stores possible labels one D-step behind x when x starts at j.
        B[] pred=Enumerable.Repeat(Full,N*N).ToArray();
        foreach(Panel p in panels){
            int[] first=Enumerable.Repeat(-1,N).ToArray();
            for(int t=p.Word.Length-1;t>=0;t--)first[p.Word[t]]=t;
            for(int c=0;c<N;c++){
                if(first[c]<0)continue;
                B after=Full;
                for(int t=p.Word.Length-1;t>=0;t--){
                    if(c==p.Word[t])after=Rot(after,-s-d)&h;
                    else if(after!=Full)after=Rot(after,-s)|(Rot(after,d-s)&passive);
                    if(t>first[c]||after==Full)continue;
                    // If the predecessor is also unread, each backward crossing
                    // costs the passing label at least two emissions by time t.
                    B allowed=Rot(after,-t*s),term=allowed;
                    for(int i=0;i<p.Limit[t]&&allowed!=Full;i++){term=Rot(term,d);allowed|=term;}
                    B banned=byCard[c]&~allowed;
                    while(banned!=0){
                        int j=Low(banned);banned&=banned-1;
                        pred[c*N+j]&=p.Seen[t];
                    }
                }
                byCard[c]&=after;if(byCard[c]==0)return "one-card";
            }
        }
        B[] slots=new B[N];
        for(int c=0;c<N;c++){
            B m=byCard[c];while(m!=0){int j=Low(m);m&=m-1;slots[j]|=Bit(c);}
        }
        if(!Match(slots))return "matching";
        // Apply the same neighboring-slot consistency even without the new bound.
        // Given a perfect matching, merely demanding different labels cannot prune
        // away every perfect matching.
        bool changed;
        do{
            changed=false;
            for(int j=0;j<N;j++){
                int prev=(j+N-d)%N;B m=slots[j],here=0,prior=0;
                while(m!=0){
                    int c=Low(m);m&=m-1;
                    B ok=pred[c*N+j]&slots[prev]&~Bit(c);
                    if(ok!=0){here|=Bit(c);prior|=ok;}
                }
                if(here==0)return "predecessor";
                if(here!=slots[j]||prior!=slots[prev])changed=true;
                slots[j]=here;slots[prev]=prior;
            }
        }while(changed);
        return Match(slots)?"survives":"predecessor";
    }

    public static void Main(string[] args)
    {
        var sets=JsonSerializer.Deserialize<Dictionary<string,int[][]>>(File.ReadAllText(args[0]))!;
        var report=new Dictionary<string,Dictionary<string,string>>();
        foreach(var (name,rows) in sets){
            var panels=rows.Select(Prepare).ToArray();
            var results=new System.Collections.Concurrent.ConcurrentDictionary<string,string>();
            Parallel.For(1,42,new ParallelOptions{MaxDegreeOfParallelism=12},d=>{
                for(int s=0;s<N;s++){
                    int r=(d+s)%N,k=Math.Min(r,N-r);
                    if(k<9)continue;
                    var status=Check(panels,d,s,k);
                    results[$"{d}/{s}"]=status;results[$"{N-d}/{(N-s)%N}"]=status;
                }
            });
            report[name]=results.OrderBy(x=>x.Key).ToDictionary();
            Console.WriteLine(name+" "+string.Join(", ",results.GroupBy(x=>x.Value).Select(g=>$"{g.Key} {g.Count()}")));
        }
        File.WriteAllText(args[1],JsonSerializer.Serialize(report));
    }
}
