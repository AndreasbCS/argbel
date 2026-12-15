Extract into C:\clingo. Run from C:\clingo.

for %s in (d_preferred s_preferred c_preferred stable grounded) do clingo argbel/tests/dbe_augmented.lp argbel/tests/dbe_augmented_check.lp argbel/ext/bel_%s.lp 0

Expected: all SATISFIABLE. Model counts 1,4,1,1,1.
Agent a time 0: p, b_arg(p,active), -b_arg(r,active) for all five.
Agent a time 1: p,q,r for all five.
Agent b at both times: d-preferred/stable/grounded p,r; s-preferred p OR r; c-preferred p.
The graph checker rejects any missing or unexpected node or edge.

for %s in (d_preferred s_preferred c_preferred stable grounded) do clingo argbel/tests/dbe_opposite.lp argbel/tests/dbe_opposite_check.lp argbel/ext/bel_%s.lp 0

Expected: all SATISFIABLE. Model counts 2,2,2,2,1.
Preferred/stable: {p,b_arg(p,active)} or {-b_arg(p,active)}.
Grounded: empty. This deliberately inconsistent input tests mutual attacks, not belief closure consistency.
