import json

from run import CORPUS,HERE,read,sha,solve


def minimize(side,row,initial):
    inspected = {(3,len(row)):initial}

    def lookup(start,end):
        if (start,end) not in inspected:
            result = solve(f"{side}_{start}_{end}",row[start:end],side,4)
            inspected[start,end] = result
            print(side,start,end,result["status"],round(result["wall"],3),flush=True)
        return inspected[start,end]["status"]

    good_start = 3
    bad_end = len(row)
    lo,hi = good_start+2,bad_end
    while lo+1<hi:
        middle = (lo+hi)//2
        status = lookup(good_start,middle)
        if status=="INFEASIBLE":
            hi = middle
        elif status in ("OPTIMAL","FEASIBLE"):
            lo = middle
        else:
            break
    bad_end = hi
    lo,hi = good_start,bad_end-2
    while lo+1<hi:
        middle = (lo+hi)//2
        trial = lookup(middle,bad_end)
        if trial=="INFEASIBLE":
            lo = middle
        elif trial in ("OPTIMAL","FEASIBLE"):
            hi = middle
        else:
            break
    good_start = lo
    assert lookup(good_start,bad_end)=="INFEASIBLE"
    boundaries = [lookup(good_start+1,bad_end),lookup(good_start,bad_end-1)]
    return dict(interval=(good_start,bad_end),trim_status=boundaries,
                all=[dict(interval=key,**value) for key,value in inspected.items()])


def main():
    original = HERE/"result.json"
    outcomes = read(original)["cases"]
    panel = read(CORPUS)["full"]["W3"]
    receipt = []
    for x in outcomes:
        assert "word" in x["blind"] and x["eyes"]["status"]=="INFEASIBLE"
        result = minimize(x["side"],panel,x["eyes"])
        print(x["side"],"selected",result["interval"],result["trim_status"],flush=True)
        receipt.append(dict(side=x["side"],**result))
    files = (CORPUS,original, HERE/"PROOF_PLAN.md", HERE/"shrink.py")
    with (HERE/"shrink.json").open("x",encoding="utf-8") as out:
        json.dump(dict(cases=receipt,hashes={p.name:sha(p) for p in files}),out,separators=(",",":"))


if __name__=="__main__":
    main()
