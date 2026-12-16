import hashlib,json,random,os
from pathlib import Path
from unittest.mock import patch
import guard_path_back as back
import unknown_guard_arc as arc
import guard_path_prefix as front
from multiprocessing import Pool
fixture=back.here/"guard_path_prefix_1_25.json"
k=json.loads(fixture.read_bytes())["result"]
heads=set(k["heads"]);trigger=set(k["trigger"])
def run(plant):
    panels=arc.rows
    if plant:
        rng=random.Random(146701);deck=rng.sample(range(83),83)
        orig=panels;panels={};raws={}
        for n,r in orig.items():
            text=rng.choices(sorted(heads),k=len(r)-1)
            if n in ("W1","E2"):
                for l,u in [(0,24),(28,32),(36,49)]:text[l:u]=raws["E1"][l:u]
            raws[n]=text;state=deck.copy();encoded=[r[0]]
            for s in text:
                encoded.append(state[s])
                if s in trigger:state[0],state[2]=state[2],state[0]
                state=state[1:]+state[:1]
            panels[n]=encoded
    reserve=panels["E5"][1:]
    if os.getenv("EYES_LAYOUT_RESERVE"):panels={**panels,"E5":panels["E5"][:1]}
    def only_layout(*args):
        cls,h,r=arc.make(*args)
        cls.extend([[p if i in heads else -p] for i,p in enumerate(h)])
        return cls,h,r
    with patch.object(back,"rows",panels),patch.object(arc,"rows",panels),patch.object(back,"make",only_layout):
        res=back.solve(1,137,30000)
    if plant and res["status"]:
        recovered=res["deck"].copy();pred=[]
        for c in reserve:
            slot=recovered.index(c)
            if slot not in heads:break
            pred.append(slot)
            if slot in res["trigger"]:recovered[0],recovered[2]=recovered[2],recovered[0]
            recovered=recovered[1:]+recovered[:1]
        res.update(root_correct=sum(a==b for a,b in zip(deck,res["deck"])),reserve_correct=sum(a==b for a,b in zip(raws["E5"],pred)),reserve_len=len(reserve),decoded=len(pred))
    print(plant,res["status"],res["stats"],flush=True)
    return res
if __name__=="__main__":
    with Pool(2) as p:result=p.map(run,(False,True))
    (back.here/("guard_layout_holdout.json" if os.getenv("EYES_LAYOUT_RESERVE") else "guard_layout_only.json")).write_text(json.dumps(dict(real=result[0],plant=result[1],heads=sorted(heads),hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (fixture,back.src,Path(__file__),Path(back.__file__),Path(arc.__file__))})))
