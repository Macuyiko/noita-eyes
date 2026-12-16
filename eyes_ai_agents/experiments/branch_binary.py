import branch_extend as ex
from branch_extend import *
class Binary(Screen):
    def __init__(self,w,rows):
        self.p=subprocess.Popen(['tmp/branch_binary.exe'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        self.n=max(map(max,w.values()))+1
        self.p.stdin.write(str(len(w))+'\n')
        for k,r in w.items():
            assert len(r)==len(rows[k]) and all(x!=y for x,y in zip(rows[k],rows[k][1:]))
            self.p.stdin.write(str(len(r))+' '+' '.join(f'{h} {c}'for h,c in zip(r,rows[k]))+'\n')
        self.p.stdin.flush()
def test():
    ties=trim()
    kept=probe(set(schedules()),ties)
    ex.Screen=Binary
    candidates=probe(kept,ties)
    print(len(candidates),Counter(tuple(sorted(k for k,i in s))for s in candidates))
    print(candidates[:3])
    return candidates
if __name__=='__main__':test()
