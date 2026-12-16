LoadPackage("smallgrp");;
outfile := "/work/catalogue.json";;
PrintTo(outfile,"{\"gap\":\"",GAPInfo.Version,"\",\"smallgrp\":\"",PackageInfo("smallgrp")[1].Version,"\",\"orders\":[75,78,81],\"counts\":[");;
for ord in [75,78,81] do
  if ord>75 then AppendTo(outfile,","); fi;
  AppendTo(outfile,NumberSmallGroups(ord));;
od;
AppendTo(outfile,"],\"groups\":[");;
first := true;;
for ord in [75,78,81] do
  for ident in [1..NumberSmallGroups(ord)] do
    gr := SmallGroup(ord,ident);; els := Elements(gr);;
    mult := List(els,x->List(els,y->Position(els,x*y)-1));;
    if not first then AppendTo(outfile,","); fi; first := false;;
    AppendTo(outfile,"{\"id\":[",ord,",",ident,"],\"identity\":",Position(els,One(gr))-1,",\"table\":",mult,"}");;
  od;
od;
AppendTo(outfile,"]}\n");;
Print("EXPORTED75/78/81 from GAP",GAPInfo.Version," SmallGrp",PackageInfo("smallgrp")[1].Version,"\n");
QUIT;
