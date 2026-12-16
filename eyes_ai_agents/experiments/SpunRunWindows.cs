using System;
using System.Linq;
using System.Collections.Generic;

public class SpunRunWindows {
    const int N=83;
    static readonly UInt128 One=(UInt128)1,Full=(One<<83)-1;
    class Chart {
        public UInt128[] Domain=Enumerable.Repeat(Full,N).ToArray();
        public int[] Owner=Enumerable.Range(0,N).ToArray(),Slot=Enumerable.Range(0,N).ToArray();
        public Chart Clone(){
            return new Chart{Domain=(UInt128[])Domain.Clone(),Owner=(int[])Owner.Clone(),Slot=(int[])Slot.Clone()};
        }
        bool Aug(int x,ref UInt128 seen){
            var opts=Domain[x]&~seen;
            while(opts!=0){
                int s=(int)UInt128.TrailingZeroCount(opts);seen|=One<<s;
                if(Owner[s]<0||Aug(Owner[s],ref seen)){Owner[s]=x;Slot[x]=s;return true;}
                opts&=~seen;
            }
            return false;
        }
        public bool Constrain(int x,UInt128 mask){
            Domain[x]&=mask;int s=Slot[x];if((Domain[x]&(One<<s))!=0)return true;
            Owner[s]=-1;UInt128 seen=0;return Aug(x,ref seen);
        }
    }
    public class Report {
        public int SingleSwitches,PairedSwitches,LongestConstant;
        public int[] ConstantCaps;
    }
    public static Report Run(int[][] rows,int[] data,int start){
        var ct=data.Skip(start).ToArray();int n=ct.Length;
        var powers=new int[3,n+1,N];
        for(int j=0;j<3;j++){
            for(int s=0;s<N;s++)powers[j,0,s]=s;
            for(int t=1;t<=n;t++)for(int s=0;s<N;s++)powers[j,t,rows[j][s]]=powers[j,t-1,s];
        }
        var masks=new Dictionary<(int,int,int,int),UInt128>();
        UInt128 Mask(int i,int length,int j,int t){
            if(masks.TryGetValue((i,length,j,t),out var m))return m;
            for(int s=j*20;s<j*20+20;s++)m|=One<<powers[i,length,powers[j,t,s]];
            masks[(i,length,j,t)]=m;return m;
        }
        // State is a single constant-class run [b,e) in class i.
        // A transition checks exact chart existence for both entire runs
        // together. The chart may vary between successive pairs of runs.
        var cost=new Dictionary<(int,int,int),int>();
        var simple=new int[n+1,3];for(int e=1;e<=n;e++)for(int i=0;i<3;i++)simple[e,i]=n+1;
        int[] caps=new int[n];int answer=n+1;
        for(int b=0;b<n;b++)for(int i=0;i<3;i++){
            var chart=new Chart();
            for(int e=b+1;e<=n;e++){
                if(!chart.Constrain(ct[e-1],Mask(i,0,i,e-b-1)))break;
                caps[b]=Math.Max(caps[b],e-b);
                simple[e,i]=Math.Min(simple[e,i],b==0?0:1+Math.Min(simple[b,(i+1)%3],simple[b,(i+2)%3]));
                if(b==0)cost[(b,e,i)]=0;
                if(!cost.TryGetValue((b,e,i),out int prev))continue;
                if(e==n)answer=Math.Min(answer,prev);
                for(int j=0;j<3;j++)if(i!=j){
                    var second=chart.Clone();
                    for(int f=e+1;f<=n;f++){
                        if(!second.Constrain(ct[f-1],Mask(i,e-b,j,f-e-1)))break;
                        var key=(e,f,j);
                        if(!cost.TryGetValue(key,out int k)||prev+1<k)cost[key]=prev+1;
                    }
                }
            }
        }
        return new Report{SingleSwitches=Math.Min(simple[n,0],Math.Min(simple[n,1],simple[n,2])),
            PairedSwitches=answer,LongestConstant=caps.Max(),ConstantCaps=caps};
    }
}
