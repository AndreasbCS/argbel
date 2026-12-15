% grounded: bipolar semantics using direct, supported and indirect defeats.
% Load only one semantics module at a time.
% out denotes nonmembership, not explicit disbelief.
% Supply arg/1, att/2 and sup/2 in a separate instance file.

% Nonempty support paths and derived defeats.
support_path(X,Y) :- sup(X,Y), arg(X), arg(Y).
support_path(X,Z) :- support_path(X,Y), sup(Y,Z), arg(Z).
defeat(X,Y) :- att(X,Y), arg(X), arg(Y).
defeat(X,Z) :- support_path(X,Y), att(Y,Z), arg(Z).
defeat(X,Z) :- att(X,Y), arg(X), support_path(Y,Z).

% d-grounded: least fixed point of defense over the defeat graph.
% At most |arguments| iterations are needed.
db_count(N) :- N = #count { X : arg(X) }.
db_step(0..N) :- db_count(N).
stage_defeated(Y,K) :- stage_in(X,K), defeat(X,Y).
stage_blocked(X,K) :- defeat(Y,X), db_step(K), not stage_defeated(Y,K).
stage_in(X,K+1) :- arg(X), db_step(K), db_step(K+1), not stage_blocked(X,K).
grounded_in(X) :- stage_in(X,N), db_count(N).
in(X) :- grounded_in(X).
out(X) :- arg(X), not in(X).
defeated(Y) :- in(X), defeat(X,Y).
:- in(X), defeated(X).

#show in/1.
#show grounded_in/1.
