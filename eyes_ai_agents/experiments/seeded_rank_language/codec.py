"""Independent adapted PM draw-order prior and full body rank table.

Draw/PRNG mathematics follows Petri Purho's MonteCarlo_NoMoreMoney source;
original unchanged notices/bytes are retained in experiments/petri_draw_sources.
The83label seed family and cipher are our explicit hypotheses, not his program.
"""
import numpy as np
from numba import njit

@njit(cache=True)
def positions():
    result=np.empty((65535,83),dtype=np.uint8)
    for si in range(65535):
        state=si+1;deck=np.arange(83,dtype=np.int64);length=83
        for place in range(83):
            hi=state//127773;lo=state-hi*127773;state=16807*lo-2836*hi
            if state<=0:state+=2147483647
            uniform=float(state)*4.656612875e-10;index=int(float(length)*uniform);assert 0<=index<length
            card=deck[index];result[si,card]=place;deck[index]=deck[length-1];length-=1
    return result

@njit(cache=True)
def popcount(x):
    x=x-((x>>np.uint64(1))&np.uint64(0x5555555555555555))
    x=(x&np.uint64(0x3333333333333333))+((x>>np.uint64(2))&np.uint64(0x3333333333333333))
    x=(x+(x>>np.uint64(4)))&np.uint64(0x0F0F0F0F0F0F0F0F)
    return int((x*np.uint64(0x0101010101010101))>>np.uint64(56))

def layout(rows):
    raw=[];first=[];repeat=[];starts=[];at=0
    for row in rows:
        starts.append(at);last={}
        for j,c in enumerate(row):
            raw.append(c);new=c not in last;first.append(new);p=0 if new else sum(when>last[c] for when in last.values());repeat.append(p-1)
            if not new:assert p>0,'No body doubles under this hypothesis'
            last[c]=j;at+=1
    return (np.array(raw,dtype=np.int64),np.array(first,dtype=np.bool_),np.array(repeat,dtype=np.int64),np.array(starts,dtype=np.int64))

@njit(cache=True)
def tables(pos,raw,first,repeat,starts):
    table=np.empty((131070,len(raw)),dtype=np.uint8);valid=np.ones(131070,dtype=np.bool_)
    for si in range(65535):
        for orientation in range(2):
            index=2*si+orientation;seen=0;low=np.uint64(0);high=np.uint64(0);panel=0
            for j in range(len(raw)):
                if panel<len(starts) and j==starts[panel]:seen=0;low=np.uint64(0);high=np.uint64(0);panel+=1
                if not first[j]:table[index,j]=repeat[j];continue
                p0=int(pos[si,raw[j]])
                if orientation:p0=82-p0
                if p0<64:
                    before=popcount(low&((np.uint64(1)<<np.uint64(p0))-np.uint64(1)));low|=np.uint64(1)<<np.uint64(p0)
                else:
                    before=popcount(low)+popcount(high&((np.uint64(1)<<np.uint64(p0-64))-np.uint64(1)));high|=np.uint64(1)<<np.uint64(p0-64)
                p=seen+p0-before;seen+=1
                if p==0:valid[index]=False;table[index,j]=0
                else:assert 1<=p<83;table[index,j]=p-1
    return table,valid
