#const n=4.
time(0..n).
agent(a). agent(b).
arg(p;q;r).
holds(a,-b_arg(p,active),0).
holds(a,b_att(p,q,active),0).
holds(a,-b_arg(q,active),1).
