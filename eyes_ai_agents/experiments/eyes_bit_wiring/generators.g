for d in [7,8] do
 for i in [1..NrTransitiveGroups(d)] do
  G:=TransitiveGroup(d,i);;
  Print(d," ",i," ",JoinStringsWithSeparator(List(GeneratorsOfGroup(G),p->JoinStringsWithSeparator(List([1..d],j->String(j^p-1)),",")),";"),"\n");
 od;
od;
QUIT;
