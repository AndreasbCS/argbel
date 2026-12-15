% stable: bipolar semantics using direct, supported and indirect defeats.
% Load only one semantics module at a time.
% out denotes nonmembership, not explicit disbelief.
% Supply arg/1, att/2 and sup/2 in a separate instance file.

% Nonempty support paths and derived defeats.
support_path(X,Y) :- sup(X,Y), arg(X), arg(Y).
support_path(X,Z) :- support_path(X,Y), sup(Y,Z), arg(Z).
defeat(X,Y) :- att(X,Y), arg(X), arg(Y).
defeat(X,Z) :- support_path(X,Y), att(Y,Z), arg(Z).
defeat(X,Z) :- att(X,Y), arg(X), support_path(Y,Z).

{ in_stable(X) } :- arg(X).
out_stable(X) :- arg(X), not in_stable(X).
defeated(Y) :- in_stable(X), defeat(X,Y).
:- in_stable(X), defeated(X).
:- out_stable(X), not defeated(X).

#show in_stable/1.
#show out_stable/1.
