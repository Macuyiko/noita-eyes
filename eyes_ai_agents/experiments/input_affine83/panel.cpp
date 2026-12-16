#include <algorithm>
#include <array>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <vector>
using namespace std;
int mod(int x){return (x%83+83)%83;}
int main(){
    ifstream in("eyes.in");vector<int> row;
    for(int p=0;p<=4;p++){int n;in>>n;row.resize(n);for(int& x:row)in>>x;}
    if(row.size()!=137)return 1;
    array<int,83> inv{};for(int i=1;i<83;i++)for(int j=1;j<83;j++)if(i*j%83==1)inv[i]=j;
    array<array<unsigned char,83>,83> ratio{};
    for(int i=0;i<83;i++)for(int j=1;j<83;j++)ratio[i][j]=i*inv[j]%83;
    int record=84;long long fitting[2]={};
    for(int beta=1;beta<83;beta++)for(int gamma=0;gamma<83;gamma++)for(int delta=0;delta<83;delta++){
        bool used[83]{};int size=0,A=1,B=0;
        for(int c:row){
            int p=mod((c-B)*inv[A]);
            if(!used[p]){used[p]=true;size++;}
            B=(B+A*(gamma*p+delta))%83;A=A*beta%83;
        }
        if(size<record){record=size;cout<<"constant "<<record<<" "<<beta<<" "<<gamma<<" "<<delta<<"\n";}
        fitting[0]++;
    }
    int constant_best=record;record=84;
    for(int h=0;h<83;h++)for(int g=0;g<83;g++){
        // Store the affine coefficients of every E(t) as a function of u, v.
        vector<array<int,3>> forms={{1,0,0},{0,1,row[0]}};
        for(int t=1;t<int(row.size());t++){
            auto a=forms[t],b=forms[t-1];array<int,3> next;
            for(int j=0;j<3;j++)next[j]=mod((1-h)*a[j]-g*b[j]+(j==2?row[t]-row[t-1]:0));
            forms.push_back(next);
        }
        // For fixed u, advance all 83 v values together. Stop counting a state
        // as soon as it is singular; count support only on reversible paths.
        for(int u=1;u<83;u++){
            array<bool,83> dead{};
            for(size_t t=1;t<forms.size();t++){
                auto a=forms[t];int q=mod(a[0]*u+a[2]);
                if(a[1])dead[mod(-q*inv[a[1]])]=true;
                else if(q==0){dead.fill(true);break;}
            }
            for(int v=0;v<83;v++)if(!dead[v]){
                fitting[1]++;
                bool used[83]{};int size=0,previous=u;
                for(size_t t=1;t<forms.size();t++){
                    auto a=forms[t];int next=(a[0]*u+a[1]*v+a[2])%83;
                    int s=ratio[next][previous];previous=next;
                    if(!used[s]){used[s]=true;size++;if(size>=record)break;}
                }
                if(size<record){record=size;cout<<"variable "<<record<<" "<<h<<" "<<g<<" "<<u<<" "<<v<<"\n";}
            }
        }
    }
    cout<<"final "<<constant_best<<" "<<record<<" "<<fitting[0]<<" "<<fitting[1]<<"\n";
}
