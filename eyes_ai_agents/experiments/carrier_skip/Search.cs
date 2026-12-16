using System;
using System.Collections.Generic;
using System.Diagnostics;

public class SkipWitness {
    public int FirstState;
    public int LastState;
    public int[] Ordinals;
}
public class SkipResult {
    public string Status;
    public int Lower;
    public int Upper;
    public long Roots;
    public long Nodes;
    public long Transitions;
    public int MaxDepth;
    public double Seconds;
    public List<SkipWitness> Witnesses = new List<SkipWitness>();
}
public class CarrierSkip {
    int modulus, multiplier, alphabet, cap, seconds;
    int[] target, ordinals;
    long nodeCap, transitionCap;
    bool aborted;
    int firstState;
    Stopwatch clock;
    SkipResult result;
    public CarrierSkip(int m,int a,int k,int c) {modulus=m;multiplier=a;alphabet=k;cap=c;}
    public int Next(int state) {
        ulong product=(ulong)state*(ulong)multiplier;
        if(modulus==2147483647 && multiplier==16807) {
            ulong folded=(product & 2147483647UL)+(product>>31);
            if(folded>=2147483647UL)folded-=2147483647UL;
            return (int)folded;
        }
        return (int)(product%(ulong)modulus);
    }
    public int Digit(int state) {
        if(modulus==2147483647 && alphabet==83) {
            double unit=(double)state*4.656612875e-10;
            return (int)(83.0*unit);
        }
        return (int)((long)alphabet*state/modulus);
    }
    public int Boundary(int digit) {
        int lo=1,hi=modulus;
        while(lo<hi) {
            int mid=lo+(hi-lo)/2;
            if(mid==modulus || Digit(mid)>=digit)hi=mid;else lo=mid+1;
        }
        return lo;
    }
    bool Budget() {
        if(result.Nodes>nodeCap || result.Transitions>transitionCap) {
            result.Status="UNKNOWN_WORK_CAP";aborted=true;return false;
        }
        if(clock.Elapsed.TotalSeconds>seconds) {
            result.Status="UNKNOWN_TIME_CAP";aborted=true;return false;
        }
        return true;
    }
    void Visit(int state,int depth) {
        if(aborted)return;
        if(result.Nodes>=nodeCap) {result.Status="UNKNOWN_WORK_CAP";aborted=true;return;}
        result.Nodes++;
        if(depth>result.MaxDepth)result.MaxDepth=depth;
        if(depth==target.Length) {
            result.Witnesses.Add(new SkipWitness {FirstState=firstState,LastState=state,Ordinals=(int[])ordinals.Clone()});
            if(result.Witnesses.Count>=128) {result.Status="UNKNOWN_WITNESS_CAP";aborted=true;}
            return;
        }
        int eligible=0;
        while(eligible<cap && !aborted) {
            if(result.Transitions>=transitionCap) {result.Status="UNKNOWN_WORK_CAP";aborted=true;return;}
            state=Next(state);result.Transitions++;
            if((result.Transitions & 65535L)==0 && !Budget())return;
            int digit=Digit(state);
            if(digit==target[depth-1])continue;
            eligible++;
            if(digit==target[depth]) {
                ordinals[depth-1]=eligible;
                Visit(state,depth+1);
            }
        }
    }
    public SkipResult Search(int[] values,int timeLimit,long nodes,long transitions) {
        if(values.Length<2)throw new ArgumentException("Need at least two observations");
        foreach(int v in values)if(v<0 || v>=alphabet)throw new ArgumentException("Invalid digit");
        target=values;ordinals=new int[values.Length-1];seconds=timeLimit;nodeCap=nodes;transitionCap=transitions;
        result=new SkipResult {Status="RUNNING",Lower=Boundary(values[0]),Upper=Boundary(values[0]+1)};
        clock=Stopwatch.StartNew();
        for(int root=result.Lower;root<result.Upper && !aborted;root++) {
            firstState=root;Visit(root,1);
            if(!aborted)result.Roots++;
            if((result.Roots & 4095L)==0 && !Budget())break;
        }
        clock.Stop();result.Seconds=clock.Elapsed.TotalSeconds;
        if(!aborted)result.Status=result.Witnesses.Count==0?"INCOMPATIBLE_COMPLETE":"COMPATIBLE_COMPLETE";
        return result;
    }
}
