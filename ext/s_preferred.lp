% s_preferred: bipolar semantics using direct, supported and indirect defeats.
% Load only one semantics module at a time.
% out denotes nonmembership, not explicit disbelief.
% Supply arg/1, att/2 and sup/2 in a separate instance file.

% Nonempty support paths and derived defeats.
support_path(X,Y) :- sup(X,Y), arg(X), arg(Y).
support_path(X,Z) :- support_path(X,Y), sup(Y,Z), arg(Z).
defeat(X,Y) :- att(X,Y), arg(X), arg(Y).
defeat(X,Z) :- support_path(X,Y), att(Y,Z), arg(Z).
defeat(X,Z) :- att(X,Y), arg(X), support_path(Y,Z).

{ in(X) } :- arg(X).
out(X) :- arg(X), not in(X).
defeated(Y) :- in(X), defeat(X,Y).
:- in(X), defeated(X).
not_defended(X) :- defeat(Y,X), not defeated(Y).
defended(X) :- arg(X), not not_defended(X).
:- in(X), not defended(X).
supported(Y) :- in(X), support_path(X,Y).
:- supported(X), defeated(X).


% Saturation: exclude candidates with a strict admissible superset.
db_context.
db_w_in(X) | db_w_out(X) :- arg(X).
db_bad :- in(X), db_w_out(X).
db_bad :- db_context, db_w_out(X) : out(X).
db_bad :- db_w_in(X), db_w_in(Y), defeat(X,Y).
db_bad :- db_w_in(X), defeat(Y,X), db_w_out(Z) : defeat(Z,Y).
db_bad :- db_w_in(X), db_w_in(Y), defeat(X,Z), support_path(Y,Z).
db_w_in(X) :- arg(X), db_bad.
db_w_out(X) :- arg(X), db_bad.
 :- not db_bad, db_context.

#show in/1.
#show out/1.
