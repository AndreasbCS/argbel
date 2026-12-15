% Load with the current argbel.lp and exactly one test input.
conflict(A,F,T) :- holds(A,b_arg(X,active),T), holds(A,-b_arg(X,active),T), F=b_arg(X,active).
conflict(A,F,T) :- holds(A,b_att(X,Y,active),T), holds(A,-b_att(X,Y,active),T), F=b_att(X,Y,active).
conflict(A,F,T) :- holds(A,b_sup(X,Y,active),T), holds(A,-b_sup(X,Y,active),T), F=b_sup(X,Y,active).
conflict(A,F,T) :- holds(A,b_belief(B,b_arg(X,active),K),T), holds(A,b_belief(B,-b_arg(X,active),K),T), F=b_belief(B,b_arg(X,active),K).
found_conflict :- conflict(A,F,T).
:- not found_conflict.
#show conflict/3.
