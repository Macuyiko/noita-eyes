from clip_flip import *
def batch4(i):
 e=policies(D)[1]
 out=[]
 for p in combinations(range(i+1,66),3):
  ts=(i,)+p
  if scanflip(ts,D,e)==2:out.append(ts)
 return out
if __name__=="__main__":
 from concurrent.futures import ProcessPoolExecutor
 with ProcessPoolExecutor(12) as pool:
  r=sum(pool.map(batch4,range(63)),[])
 print(len(r),r[:12]);Path(__file__).with_suffix('.json').write_text(json.dumps(r))

