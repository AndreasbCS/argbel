from itertools import product
# 0 unknown, 1 belief, -1 disbelief; each source has independent attack/support flags.
count=0; clashes=0; coverage=[0]*4
for sources in product(list(product((-1,0,1),(False,True),(False,True))),repeat=3):
    attacks=[v for v,a,s in sources if a]; supports=[v for v,a,s in sources if s]
    rules=[1 in attacks and all(v==-1 for v in supports),1 in supports and all(v==-1 for v in attacks),-1 in attacks and all(v==-1 for v in attacks) and all(v==1 for v in supports),-1 in supports and all(v==-1 for v in supports) and all(v==1 for v in attacks)]
    for i,r in enumerate(rules): coverage[i]+=r
    for previous in (-1,0,1):
        conclusions=({-1} if rules[0] or rules[3] else set())|({1} if rules[1] or rules[2] else set())
        result=conclusions or ({previous} if previous else set())
        count+=1; clashes+=len(result)>1
print('Local transitions:',count,'contradictions:',clashes,'axiom activations:',coverage)
