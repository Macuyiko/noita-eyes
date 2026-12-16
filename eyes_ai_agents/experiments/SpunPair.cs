using System;
using System.Collections.Generic;
using System.Linq;

public class SpunPair {
    class Node {
        public int Label;
        public List<Node> Children=new List<Node>();
    }
    const int N=83, P=N*N;
    readonly Node root=new Node { Label=-1 };
    readonly int[][] step;
    readonly byte[] all=Enumerable.Repeat((byte)1,P).ToArray();
    public SpunPair(int[][] rows,int[][] panels,int start) {
        foreach (var panel in panels) {
            var node=root;
            foreach(int x in panel.Skip(start)) {
                var child=node.Children.Find(n=>n.Label==x);
                if(child==null) {child=new Node{Label=x};node.Children.Add(child);}
                node=child;
            }
        }
        step=rows.Select(row=>Enumerable.Range(0,P)
            .Select(s=>N*row[s/N]+row[s%N]).ToArray()).ToArray();
    }
    byte[] Before(Node node,int a,int b) {
        var after=all;
        foreach(var child in node.Children) {
            var branch=Before(child,a,b);
            if(branch==all)continue;
            if(after==all) after=branch;
            else for(int s=0;s<P;s++)after[s]&=branch[s];
        }
        bool hitA=node.Label==a, hitB=node.Label==b;
        if(node.Label<0 || (after==all && !hitA && !hitB))return after;
        var before=new byte[P];int total=0;
        for(int x=0;x<N;x++){
            int gx=x/20;
            for(int y=0;y<N;y++){
                int s=N*x+y;
                int j=hitA?gx:(hitB?y/20:-1);
                byte ok=j<0?(byte)(after[step[0][s]]|after[step[1][s]]|after[step[2][s]])
                           :j<3?after[step[j][s]]:(byte)0;
                before[s]=ok;total+=ok;
            }
        }
        return total==P?all:before;
    }
    public byte[] Allowed(int a,int b) {
        var valid=Before(root,a,b);
        var packed=new byte[(P+7)/8];
        for(int s=0;s<P;s++)
            if(s/N!=s%N && valid[s]!=0)packed[s/8]|=(byte)(1<<(s%8));
        return packed;
    }
}
