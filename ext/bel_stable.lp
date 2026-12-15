% stable: bipolar semantics using direct, supported and indirect defeats.
% Load only one semantics module at a time.
% out denotes nonmembership, not explicit disbelief.
% DBE graph: shared declared BAF augmented with belief atoms at A,T.
% The existing belief terms are used directly as graph nodes.
b_arg(X, A, T) :- arg(X), agent(A), time(T).
b_arg(b_arg(X, active), A, T) :- arg(X), agent(A), time(T), holds(A, b_arg(X, active), T).
b_arg(-b_arg(X, active), A, T) :- arg(X), agent(A), time(T), holds(A, -b_arg(X, active), T).

% Original relations are retained unless explicitly disbelieved.
b_att(X, Y, A, T) :- att(X, Y), arg(X), arg(Y), agent(A), time(T), not holds(A, -b_att(X, Y, active), T).
b_sup(X, Y, A, T) :- sup(X, Y), arg(X), arg(Y), agent(A), time(T), not holds(A, -b_sup(X, Y, active), T).

% Attacks and supports over beliefs, restricted to existing nodes.
b_att(-b_arg(X, active), X, A, T) :- b_arg(-b_arg(X, active), A, T), arg(X).
b_att(-b_arg(X, active), b_arg(X, active), A, T) :- b_arg(-b_arg(X, active), A, T), b_arg(b_arg(X, active), A, T), arg(X).
b_att(b_arg(X, active), -b_arg(X, active), A, T) :- b_arg(b_arg(X, active), A, T), b_arg(-b_arg(X, active), A, T), arg(X).
b_sup(b_arg(X, active), X, A, T) :- b_arg(b_arg(X, active), A, T), arg(X).

% Nonempty support paths and derived defeats.
support_path(X,Y,A,T) :- b_sup(X,Y,A,T), b_arg(X,A,T), b_arg(Y,A,T).
support_path(X,Z,A,T) :- support_path(X,Y,A,T), b_sup(Y,Z,A,T), b_arg(Z,A,T).
defeat(X,Y,A,T) :- b_att(X,Y,A,T), b_arg(X,A,T), b_arg(Y,A,T).
defeat(X,Z,A,T) :- support_path(X,Y,A,T), b_att(Y,Z,A,T), b_arg(Z,A,T).
defeat(X,Z,A,T) :- b_att(X,Y,A,T), b_arg(X,A,T), support_path(Y,Z,A,T).

{ in_stable(X,A,T) } :- b_arg(X,A,T).
out_stable(X,A,T) :- b_arg(X,A,T), not in_stable(X,A,T).
defeated(Y,A,T) :- in_stable(X,A,T), defeat(X,Y,A,T).
:- in_stable(X,A,T), defeated(X,A,T).
:- out_stable(X,A,T), not defeated(X,A,T).

#show in_stable/3.
#show out_stable/3.
