LoadPackage("smallgrp");;
outfile := "/work/catalogue.json";;
count := NumberSmallGroups(72);;
PrintTo(outfile,"{\"gap\":\"",GAPInfo.Version,"\",\"smallgrp\":\"",PackageInfo("smallgrp")[1].Version,"\",\"count\":",count,",\"groups\":[");;
for ident in [1..count] do
  gr := SmallGroup(72,ident);;
  els := Elements(gr);;
  mult := List(els,x->List(els,y->Position(els,x*y)-1));;
  if ident>1 then AppendTo(outfile,","); fi;
  AppendTo(outfile,"{\"id\":[72,",ident,"],\"identity\":",Position(els,One(gr))-1,",\"table\":",mult,"}");;
od;
AppendTo(outfile,"]}\n");;
Print("EXPORTED ",count," groups of order72 from GAP",GAPInfo.Version,"/SmallGrp",PackageInfo("smallgrp")[1].Version,"\n");
QUIT;
