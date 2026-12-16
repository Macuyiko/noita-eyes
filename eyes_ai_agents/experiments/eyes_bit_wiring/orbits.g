for d in [7,8] do
  for i in [1..NrTransitiveGroups(d)] do
    G:=TransitiveGroup(d,i);;
    orbs:=OrbitsDomain(G,Combinations([1..d]),OnSets);;
    Print(d," ",i," ",Size(G)," ",JoinStringsWithSeparator(List(orbs,o->String(Length(o))),","),"\n");
  od;
od;
QUIT;
