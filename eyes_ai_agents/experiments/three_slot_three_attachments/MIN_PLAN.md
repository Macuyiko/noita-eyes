# Shorten the recovered W3 recipe

The first pooled W3 replay uses 13 observed nonroot
inputs. Keep the same one-parent model and minimize
the number of nonroot next-use chains. Use the verified
W3 word only as a solver hint. Retain the exact cost of
any improved physical replay and the solver's provisional
lower bound. Require OPTIMAL before calling the minimum
exact. This is an exposed-data criterion, and the cross-
panel test retains its original frozen capacities.
Use eight workers and 35 seconds on the full W3 body.
