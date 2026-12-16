"""Tighten fixed-anchor bounds with two marked cards and exact one-anchor returns."""

import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor,as_completed
from itertools import combinations
from pathlib import Path
from time import monotonic

from run import CORPUS,HERE,ROOT,digest,profile


def one_anchor(rows,n):
    required = [g for g in profile(rows,n)[0] if g<=n]
    best,achieved = n,[]
    for shift in range(1,n):
        values = sorted({g*shift%n for g in required})
        circular = [b-a for a,b in zip(values,values[1:])]+[values[0]+n-values[-1]]
        widest = max(circular)
        width = n-widest+1
        if width<best:
            achieved.clear()
            best = width
        if width==best:
            for i,gap in enumerate(circular):
                if gap==widest:
                    anchor = (-values[(i+1)%len(values)])%n
                    achieved.append([shift,anchor])
    return dict(lags=required,min_width=best,settings=achieved,zero_stride_min_width=n-1)


def patterns(rows):
    layouts = {}
    for p,row in enumerate(rows):
        for length in (7,8,9):
            for t in range(len(row)-length+1):
                win = row[t:t+length]
                duplicate = [c for c,count in Counter(win).items() if count>=2]
                for first,other in combinations(duplicate,2):
                    data = tuple(0 if c==first else 1 if c==other else 2 for c in win)
                    begin = next(i for i,c in enumerate(data) if c!=2)
                    end = max(i for i,c in enumerate(data) if c!=2)+1
                    sig = data[begin:end]
                    # The order of duplicate labels is their first appearance.
                    assert sig[0]==0
                    layouts.setdefault(sig,[p,t+begin,t+end,first,other])
    return layouts


def two_cards(sig,anchors,n,k,s):
    rot = [(p+s)%n for p in range(n)]
    state = {(rot[a],y) for a in anchors for y in range(n) if y!=rot[a]}
    for mode in sig[1:]:
        after = set()
        if mode==0:
            for x,y in state:
                if x<k:
                    after.update((rot[a],rot[x] if y==a else rot[y]) for a in anchors)
        elif mode==1:
            for x,y in state:
                if y<k:
                    after.update((rot[y] if x==a else rot[x],rot[a]) for a in anchors)
        else:
            for x,y in state:
                if any(a!=x and a!=y for a in anchors) and k>int(x<k)+int(y<k):
                    after.add((rot[x],rot[y]))
                if x in anchors:
                    after.update((rot[h],rot[y]) for h in range(k) if h!=x and h!=y)
                if y in anchors:
                    after.update((rot[x],rot[h]) for h in range(k) if h!=x and h!=y)
        state = after
        if not state:
            return False
    return True


def job(k,shift,cases,views,deadline):
    answers = []
    for index,(anchors,wanted) in enumerate(cases):
        if index%8==0 and monotonic()>=deadline:
            answers.extend([None]*(len(cases)-index))
            break
        checked = {}
        fail = []
        for frame,flag in enumerate(wanted):
            result = None
            if flag:
                for i,sig in enumerate(views[frame]):
                    if sig not in checked:
                        checked[sig] = two_cards(sig,anchors,83,k,shift)
                    if not checked[sig]:
                        result = i
                        break
            fail.append(result)
        answers.append(fail)
    return answers


def main():
    data = json.loads(CORPUS.read_bytes())
    rows = [data["full"][p] for p in data["names"]]
    assert sum(map(len,rows))==1036
    prior_file = HERE/"result.json"
    prior = json.loads(prior_file.read_bytes())
    source = [rows,[r[1:] for r in rows]]
    cuts = [one_anchor(rows,83) for rows in source]
    examples = [patterns(rows) for rows in source]
    view = [sorted(v,key=lambda p:(len(p),p)) for v in examples]
    print("one anchor",[b["min_width"] for b in cuts],"two-card patterns",list(map(len,view)),flush=True)
    started = monotonic()
    deadline = started+180
    grid = {}
    with ProcessPoolExecutor(max_workers=6) as pool:
        wait = {}
        for k,scope in prior["results"].items():
            k = int(k)
            grid[k] = {}
            for stride,row in scope["strides"].items():
                s = int(stride)
                assert row["closed"]
                lookup = [bytes.fromhex(x) for x in row["by_size"]["2"]["bitmaps"]]
                choices = []
                sites = [a for a in range(83) if (a+s)%83>=k]
                for j,anchors in enumerate(combinations(sites,2)):
                    want = [bool(out[j//8]>>(j%8)&1) for out in lookup]
                    if any(want):
                        choices.append((anchors,want))
                if choices:
                    f = pool.submit(job,k,s,choices,view,deadline)
                    wait[f] = k,s,choices
        for task in as_completed(wait):
            k,s,choices = wait[task]
            grid[k][s] = [dict(anchors=a,frames=w,failure=r) for (a,w),r in zip(choices,task.result(),strict=True)]
    for k,val in grid.items():
        all_cases = [r for rows in val.values() for r in rows]
        for f in (0,1):
            sourced = [r for r in all_cases if r["frames"][f]]
            count = sum(r["failure"] is not None and r["failure"][f] is not None for r in sourced)
            print(k,f,len(sourced),count,"unresolved",sum(r["failure"] is None for r in sourced),flush=True)
    patterns_receipt = [[dict(trace=p,witness=example[p]) for p in sigs]
                        for example,sigs in zip(examples,view,strict=True)]
    paths = (CORPUS,prior_file,Path(__file__),HERE/"run.py",HERE/"JOINT_PLAN.md")
    report = dict(width_projection=cuts,patterns=patterns_receipt,joint=grid,seconds=monotonic()-started,
                  hashes={str(p.relative_to(ROOT)):digest(p) for p in paths})
    (HERE/"joint.json").write_text(json.dumps(report,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
