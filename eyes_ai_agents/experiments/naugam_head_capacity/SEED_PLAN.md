# Recover physical seeds from the partner-capacity relaxation

For D33 S8 K41 only, retain the initial permutations
returned by the first 64 price rounds, instead of treating
a feasible relaxation as a key. The price loop sees only
the two-thirds calibration prefixes. Score those candidate
permutations by exact physical replay on the calibration
trie. Use the four best distinct seeds as starts for the
same four-stage annealer from N503. Freeze the final
training-selected candidate for the reserve. Compare with
N503's four random starts under the identical annealing
budget, disclosing the extra seed-generation work. Use the
same previously frozen N503 plants and actual framings.
No language claim from selector replay alone.
