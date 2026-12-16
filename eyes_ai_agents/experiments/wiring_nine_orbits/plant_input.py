from pathlib import Path
p=Path("experiments/wiring_nine_orbits")
f=(p/"families.txt").read_text().splitlines()
id,n,ng,width,_=map(int,f[0].split())
pl=(p/"plant.txt").read_text().splitlines()
edges=pl[1+n:]
(p/"fastplant.txt").write_text("\n".join([" ".join(map(str,(id,n,ng,width,len(edges)))),*f[1:2+ng],*edges])+"\n")
