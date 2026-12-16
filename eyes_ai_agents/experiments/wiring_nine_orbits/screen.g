EyeOrbitScreen := function(d)
local reps,g,words,orbs,lens,p,gens;
reps:=List(ConjugacyClassesSubgroups(SymmetricGroup(d)),Representative);
words:=Combinations([1..d]);
for g in reps do
orbs:=OrbitsDomain(g,words,OnSets);
lens:=SortedList(List(orbs,Length));
gens:=List(GeneratorsOfGroup(g),p->List([1..d],x->x^p-1));
AppendTo("/work/groups.txt",d,"|",Size(g),"|",String(gens),"|",String(lens),"\n");
od;
end;;
SetPrintFormattingStatus(OutputTextUser(),false);;
PrintTo("/work/groups.txt","");; EyeOrbitScreen(8);;
EyeOrbitScreen(9);;
QUIT;
