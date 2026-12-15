#const n=4.
time(0..n).
agent(a). agent(b).
arg(p;q;r).
holds(a,b_belief(b,b_arg(p,active),1),0).
holds(a,b_belief(b,-b_arg(p,active),2),1).
