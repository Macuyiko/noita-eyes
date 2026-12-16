from clip_pack import *
import subprocess,os
p=Path(__file__)
source=p.with_name('clip_layout_check.json')
def specs():
 gs=west(D,[])
 giant=max(components(sum(gs,[])),key=len)
 for row in json.loads(source.read_bytes())['layouts']:
  r={int(k):v for k,v in row['west'].items()}
  def chart(g,m):
   x,y=g[0]
   return [m,(r[y]-m*r[x])%83]
  yield chart(gs[0],row['before'])+chart(gs[1],row['after'])+[1,82,-1]+[r[x] if x in giant else -1 for x in range(83)]
def run(data,spec,guard,limit=3000000):
 vals=[guard,limit]+data['W4'][21:101]+data['E5'][21:99]
 for i,row in enumerate(spec):vals.extend([i]+row)
 z=subprocess.run([str(Path(os.environ["TEMP"])/'clip_insert.exe')],input=' '.join(map(str,vals)),text=True,capture_output=True,check=True)
 stats=[];hits=[]
 for line in z.stdout.splitlines():
  tag,*xs=line.split()
  if tag=='end':stats.append(list(map(int,xs)))
  else:hits.append([*map(int,xs[:4]),xs[4],list(map(int,xs[5:]))])
 return stats,hits
if __name__=="__main__":
 for g in [0,1]:
  stats,hits=run(D,list(specs()),g,30000000)
  print(g,sum(x[1] for x in stats),len(hits),[x for x in stats if x[2] or x[3]],sum(x[4] for x in stats),flush=True)
