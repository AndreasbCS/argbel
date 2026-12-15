% grounded: bipolar semantics using direct, supported and indirect defeats.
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

% d-grounded: least fixed point of defense over the defeat graph.
% At most |arguments| iterations are needed.
db_count(N,A,T) :- agent(A), time(T), N = #count { X : b_arg(X,A,T) }.
db_step(0..N,A,T) :- db_count(N,A,T).
stage_defeated(Y,K,A,T) :- stage_in(X,K,A,T), defeat(X,Y,A,T).
stage_blocked(X,K,A,T) :- defeat(Y,X,A,T), db_step(K,A,T), not stage_defeated(Y,K,A,T).
stage_in(X,K+1,A,T) :- b_arg(X,A,T), db_step(K,A,T), db_step(K+1,A,T), not stage_blocked(X,K,A,T).
grounded_in(X,A,T) :- stage_in(X,N,A,T), db_count(N,A,T).
in(X,A,T) :- grounded_in(X,A,T).
out(X,A,T) :- b_arg(X,A,T), not in(X,A,T).
defeated(Y,A,T) :- in(X,A,T), defeat(X,Y,A,T).
:- in(X,A,T), defeated(X,A,T).

#show in/3.
#show grounded_in/3.
