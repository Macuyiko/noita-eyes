LoadPackage("transgrp");;
outfile := "/work/catalogue.json";;
count := NumberTransitiveGroups(9);;
PrintTo(outfile,"{\"gap\":\"",GAPInfo.Version,"\",\"transgrp\":\"",PackageInfo("transgrp")[1].Version,"\",\"degree\":9,\"count\":",count,",\"groups\":[");;
for ident in [1..count] do
  gr := TransitiveGroup(9,ident);;
  gens := List(GeneratorsOfGroup(gr),p->List([1..9],x->x^p-1));;
  classes := List(ConjugacyClasses(gr),Representative);;
  has3 := ForAny(classes,p->Order(p)=3 and NrMovedPoints(p)=3);;
  has4 := ForAny(classes,p->Order(p)=4 and NrMovedPoints(p)=4);;
  sizes := SortedList(List(OrbitsDomain(gr,Combinations([1..9],3),OnSets),Length));;
  if ident>1 then AppendTo(outfile,","); fi;
  AppendTo(outfile,"{\"id\":[9,",ident,"],\"order\":",Size(gr),",\"primitive\":",IsPrimitive(gr,[1..9]),",\"has3\":",has3,",\"has4\":",has4,",\"triple_orbits\":",sizes,",\"generators\":",gens,"}");;
od;
AppendTo(outfile,"]}\n");;
Print("EXPORTED",count," degree9 groups GAP",GAPInfo.Version," TransGrp",PackageInfo("transgrp")[1].Version,"\n");
QUIT;
