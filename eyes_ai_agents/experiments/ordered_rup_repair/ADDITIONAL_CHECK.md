# Additional certificate check, before its outcome

The new exact-frozen-formula Glucose4proof has1924148lines and is currently
being checked by N728's RUPchecker. Its plain text is large. Also check the
SAME certificate with the already compiled independent upstream drat-trim C
checker from N693, <=300s, while the RUPcheck runs. No model/proof/parameters
changed or additional native search. Retain both verification outcomes even
if they differ. DRATacceptance verifies UNSAT but is not a claim that every
step was individually verified as RUP by that checker. Old ORToolsproof stays
rejected. Reject the known false empty proof first; no cherry-picked prefixes.
