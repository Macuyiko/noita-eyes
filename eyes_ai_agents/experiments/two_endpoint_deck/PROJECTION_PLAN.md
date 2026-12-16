# Linear repeat projection

Before running this second formulation, freeze the same eight
cases and twelve-second budget. Allow endpoint bits to vary at
each event, except for the equality groups. For each repeated
eye, use one linear equality for its rank and keep ranks in
1..81. Drop the requirement that unrelated events using the
same rank share the endpoint bit. This is a relaxation.
An infeasible result also excludes the exact repeat model.
A passing result localizes the remaining constraint.

The linear projection excludes all eight cases. For each
case add separately assumable groups and repeat bounds,
obtain an infeasible core, then greedily shrink it in the
returned order. Audit the resulting small Boolean system
by direct truth-table enumeration when it has at most
20 free event bits. No shift in the model or ties.
