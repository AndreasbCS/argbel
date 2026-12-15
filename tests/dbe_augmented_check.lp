expected_arg(X,A,T) :- arg(X), agent(A), time(T).
expected_arg(b_arg(p,active),a,0).
expected_arg(-b_arg(r,active),a,0).
expected_att(p,q,a,0).
expected_att(p,q,b,T) :- time(T).
expected_att(-b_arg(r,active),r,a,0).
expected_sup(r,q,a,0).
expected_sup(r,q,b,T) :- time(T).
expected_sup(b_arg(p,active),p,a,0).
:- expected_arg(X,A,T), not b_arg(X,A,T).
:- b_arg(X,A,T), not expected_arg(X,A,T).
:- expected_att(X,Y,A,T), not b_att(X,Y,A,T).
:- b_att(X,Y,A,T), not expected_att(X,Y,A,T).
:- expected_sup(X,Y,A,T), not b_sup(X,Y,A,T).
:- b_sup(X,Y,A,T), not expected_sup(X,Y,A,T).
