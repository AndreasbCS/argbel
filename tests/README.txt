Run from inside argbel, with clingo in its parent directory.
Linux/macOS: ../clingo tests/conflict_support.lp ext/s_preferred.lp 0
Windows PowerShell: ..\clingo.exe tests/conflict_support.lp ext/s_preferred.lp 0
Load one semantics module at a time. 0 enumerates all answer sets.
Compare the in atoms (in_stable for stable); out is nonmembership.
Expected extensions, independently calculated by exhaustive subset enumeration:
Instance           d-preferred  s-preferred       c-preferred  stable    grounded
conflict_support   {a,h}        {a}, {h}           {h}          {a,h}     {a,h}
chain              {a,c}        {a,c}              {a,c}        {a,c}     {a,c}
unequal            {a,b,h}      {h}, {a,b}         {h}          {a,b,h}   {a,b,h}
paths              {a,b,c}      {a,b,c}            {a,b,c}      {a,b,c}   {a,b,c}
cycle              {a}, {b}     {a}, {b}           {a}, {b}     {a}, {b}  {}
The cycle test extends the definitions beyond the paper's acyclicity assumption.
The unequal test distinguishes inclusion maximality from maximum cardinality.

Belief test (standalone, do not load argbel.lp):
../clingo tests/belief.lp ext/bel_s_preferred.lp 0
Expected two answer sets: at (a,0), either {p} or {h}; at (a,1), {p,q,h};
at (b,0), {q}; at (b,1), {p}. For d-preferred/stable/grounded, (a,0) is
{p,h}; for c-preferred it is {h}. Other slices unchanged.

Integration smoke test:
../clingo argbel.lp ext/bel_d_preferred.lp 0
This uses the original holds-based active argument interface, not the new
manuscript's full DBE construction with belief atoms as nodes. Main program
unchanged. The integration result depends on the original belief rules.

Source: Cayrol and Lagasquie-Schiex (2005), Definitions 3-13; grounded
is Dung grounded on the derived defeat graph. Preferred uses disjunctive
saturation to rule out strict admissible supersets. No cardinality optimization.
Clingo unavailable in the build environment; ASP execution not verified.
