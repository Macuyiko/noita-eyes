"""Compiled scoring of a map after profiling out the root permutation."""

import math

import numpy as np
from numba import njit,prange


@njit
def credits(cards,flags,ends,k,s,gamma):
    n = len(gamma)
    backward = np.empty(n,np.int32)
    for i in range(n):
        backward[gamma[i]] = i
    hit = np.zeros((n,n),np.int16)
    deck = np.empty(n,np.int32)
    other = np.empty(n,np.int32)
    time = 0
    for end in ends:
        for j in range(n):
            deck[j] = j
        offset = 0
        while time < end:
            c = cards[time]
            if flags[time]:
                hit[c,deck[offset]] += 4
                for j in range(n):
                    place = backward[j]+offset
                    if place>=n:
                        place -= n
                    other[j] = deck[place]
                deck,other = other,deck
                offset = 0
            else:
                place = offset+1
                for _ in range(1,k):
                    if place==n:
                        place = 0
                    hit[c,deck[place]] += 1
                    place += 1
                offset += s
                if offset>=n:
                    offset -= n
            time += 1
    return hit


@njit
def preferred(hit,demand,admitted):
    n = len(demand)
    loss = 0
    degrees = np.zeros(n,np.int32)
    sites = np.empty((n,n),np.int32)
    for c in range(n):
        best = -1
        count = 0
        for j in range(n):
            if not admitted[c,j]:
                continue
            if hit[c,j]>best:
                best = hit[c,j]
                count = 0
            if hit[c,j]==best:
                sites[c,count] = j
                count += 1
        degrees[c] = count
        loss += demand[c]-best
    owner = np.full(n,-1,np.int32)
    queue = np.empty(n,np.int32)
    seen = np.empty(n,np.int32)
    prev = np.empty(n,np.int32)
    failures = 0
    for root in np.argsort(degrees):
        queue[0] = root
        prev[:] = -2
        prev[root] = -1
        seen[:] = -1
        at,count = 0,1
        finish = -1
        while at<count and finish<0:
            c = queue[at]
            at += 1
            for ix in range(degrees[c]):
                place = sites[c,ix]
                if seen[place]>=0:
                    continue
                seen[place] = c
                other = owner[place]
                if other<0:
                    finish = place
                    break
                if prev[other]==-2:
                    prev[other] = place
                    queue[count] = other
                    count += 1
        if finish<0:
            failures += 1
        else:
            place = finish
            while place>=0:
                c = seen[place]
                owner[place] = c
                place = prev[c]
    return loss,failures,owner


@njit
def evaluate(cards,flags,ends,k,s,gamma,demand,admitted):
    hit = credits(cards,flags,ends,k,s,gamma)
    m,d,q = preferred(hit,demand,admitted)
    return m+d,m,d,q


@njit(parallel=True)
def search(cards,flags,ends,k,s,demand,admitted,map_support,starts,seeds,steps):
    nstarts,n = starts.shape
    maps = np.empty_like(starts)
    initial = np.empty(nstarts,np.int32)
    best = np.empty(nstarts,np.int32)
    counts = np.zeros((nstarts,3),np.int32)
    roots = np.full_like(starts,-1)
    for j in prange(nstarts):
        np.random.seed(seeds[j])
        current = starts[j].copy()
        hist = current.copy()
        loss,_,_,_ = evaluate(cards,flags,ends,k,s,current,demand,admitted)
        score = loss
        initial[j] = loss
        for t in range(steps):
            if score==0:
                break
            counts[j,0] += 1
            a,b = np.random.randint(1,n),np.random.randint(1,n)
            if a==b:
                continue
            c = a
            if np.random.random()<0.10:
                c = np.random.randint(1,n)
                if c==a or c==b:
                    continue
            x,y,z = current[a],current[b],current[c]
            if not (map_support[a,y] and map_support[b,z] and map_support[c,x]):
                continue
            current[a],current[b] = y,z
            if c!=a:
                current[c] = x
            counts[j,1] += 1
            nxt,_,_,_ = evaluate(cards,flags,ends,k,s,current,demand,admitted)
            change = nxt-loss
            heat = 6*math.exp(math.log(0.25/6)*t/max(1,steps-1))
            if change<=0 or np.random.random()<math.exp(-change/heat):
                loss = nxt
                counts[j,2] += 1
                if loss<score:
                    score = loss
                    hist[:] = current
            else:
                current[a],current[b] = x,y
                if c!=a:
                    current[c] = z
        maps[j] = hist
        best[j] = score
        if score==0:
            _,_,_,root = evaluate(cards,flags,ends,k,s,hist,demand,admitted)
            roots[j] = root
    return initial,best,maps,roots,counts
