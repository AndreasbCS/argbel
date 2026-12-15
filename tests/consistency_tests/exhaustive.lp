#const n=4.
time(0..n).
agent(a). agent(b).
arg(p;q;r).
% Each ordinary belief independently positive, negative, or unknown.
0 { holds(a,b_arg(X,active),0); holds(a,-b_arg(X,active),0) } 1 :- arg(X).
0 { holds(a,b_att(X,Y,active),0); holds(a,-b_att(X,Y,active),0) } 1 :- arg(X),arg(Y),X!=Y.
0 { holds(a,b_sup(X,Y,active),0); holds(a,-b_sup(X,Y,active),0) } 1 :- arg(X),arg(Y),X!=Y.
0 { holds(a,b_belief(b,b_arg(X,active),1),0); holds(a,b_belief(b,-b_arg(X,active),1),0) } 1 :- arg(X).
