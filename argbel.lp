#show holds/3.
#show occurs/3.
#show truthful_move/3.
#show bluff_move/3.
#show lie_move/3.
#show belief_change/4.
#show indirect_influence/5.
#show intent/5.
#show successful_manipulation/4.

%% AXIOMS

%% Active/inactive state axioms for arguments, attacks, and supports (common to all agents)
holds(arg_s(X, inactive), T) :- arg(X), time(T), not holds(arg_s(X, active), T).
holds(att_s(X, Y, inactive), T) :- arg(X), arg(Y), time(T), not holds(att_s(X, Y, active), T). 
holds(sup_s(X, Y, inactive), T) :- arg(X), arg(Y), time(T), not holds(sup_s(X, Y, active), T). 

% Inertia for argumentation framework states (common to all agents)
holds(arg_s(X, active), T+1) :- holds(arg_s(X, active), T), arg(X), time(T), T < n, not holds(arg_s(X, inactive), T+1).
holds(arg_s(X, inactive), T+1) :- holds(arg_s(X, inactive), T), arg(X), time(T), T < n, not holds(arg_s(X, active), T+1).
holds(att_s(X, Y, active), T+1) :- holds(att_s(X, Y, active), T), arg(X), arg(Y), time(T), T < n, not holds(att_s(X, Y, inactive), T+1).
holds(att_s(X, Y, inactive), T+1) :- holds(att_s(X, Y, inactive), T), arg(X), arg(Y), time(T), T < n, not holds(att_s(X, Y, active), T+1).
holds(sup_s(X, Y, active), T+1) :- holds(sup_s(X, Y, active), T), arg(X), arg(Y), time(T), T < n, not holds(sup_s(X, Y, inactive), T+1).
holds(sup_s(X, Y, inactive), T+1) :- holds(sup_s(X, Y, inactive), T), arg(X), arg(Y), time(T), T < n, not holds(sup_s(X, Y, active), T+1).

%% Inertia rules for nested beliefs
holds(A,b_belief(B,b_arg(X,active),T+2),T+1):-
    holds(A,b_belief(B,b_arg(X,active),T+1),T),
    not holds(A,b_belief(B,-b_arg(X,active),T+2),T+1),
    agent(A),agent(B),arg(X),
    time(T),time(T+1),time(T+2),A!=B.

holds(A,b_belief(B,-b_arg(X,active),T+2),T+1):-
    holds(A,b_belief(B,-b_arg(X,active),T+1),T),
    not holds(A,b_belief(B,b_arg(X,active),T+2),T+1),
    agent(A),agent(B),arg(X),
    time(T),time(T+1),time(T+2),A!=B.

%% Active/inactive state axioms for beliefs by agent
holds(A, b_arg(X, inactive), T) :- 
	arg(X), agent(A), time(T), 
	not holds(A, b_arg(X, active), T).
	
holds(A, b_att(X, Y, inactive), T) :- 
	arg(X), arg(Y), agent(A), time(T), 
	not holds(A, b_att(X, Y, active), T).
	
holds(A, b_sup(X, Y, inactive), T) :- 
	arg(X), arg(Y), agent(A), time(T), 
	not holds(A, b_sup(X, Y, active), T).

holds(A, -b_arg(X, inactive), T) :- 
	arg(X), agent(A), time(T), 
	not holds(A, -b_arg(X, active), T).

holds(A, -b_att(X, Y, inactive), T) :- 
    arg(X), arg(Y), agent(A), time(T), 
    not holds(A, -b_att(X, Y, active), T).

holds(A, -b_sup(X, Y, inactive), T) :- 
    arg(X), arg(Y), agent(A), time(T), 
    not holds(A, -b_sup(X, Y, active), T).


%% Belief Change Attack Axiom (BCA) by agent
bca_block(A,Y,T):-
    holds(A,b_sup(R,Y,active),T),
    not holds(A,-b_arg(R,active),T).

holds(A, -b_arg(Y, active), T+1) :-
    arg(X), arg(Y), agent(A), time(T), T < n,
    holds(A, b_arg(X, active), T),
    holds(A, b_att(X, Y, active), T),
    not bca_block(A,Y,T).

holds(A, b_arg(Y, inactive), T+1) :-
    arg(X), arg(Y), agent(A), time(T), T < n,
    holds(A, b_arg(X, active), T),
    holds(A, b_att(X, Y, active), T),
    not bca_block(A,Y,T).


%% Belief Change Support Axiom (BCS) by agent
bcs_block(A,Y,T):-
    holds(A,b_att(R,Y,active),T),
    not holds(A,-b_arg(R,active),T).

holds(A, b_arg(Y, active), T+1) :-
    arg(X), arg(Y), agent(A), time(T), T < n,
    holds(A, b_arg(X, active), T),
    holds(A, b_sup(X, Y, active), T),
    not bcs_block(A,Y,T).

holds(A, -b_arg(Y, inactive), T+1) :-
    arg(X), arg(Y), agent(A), time(T), T < n,
    holds(A, b_arg(X, active), T),
    holds(A, b_sup(X, Y, active), T),
    not bcs_block(A,Y,T). 


%% Belief Negation Attack Axiom (BNA) by agent
bna_block(A,Y,T):-
    holds(A,b_sup(R,Y,active),T),
    not holds(A,b_arg(R,active),T).

holds(A, b_arg(Y, active), T+1) :-
    arg(X), arg(Y), agent(A), time(T), T < n,
    holds(A, -b_arg(X, active), T),
    holds(A, b_att(X, Y, active), T),
    not bcs_block(A,Y,T),
    not bna_block(A,Y,T).

holds(A, -b_arg(Y, inactive), T+1) :-
    arg(X), arg(Y), agent(A), time(T), T < n,
    holds(A, -b_arg(X, active), T),
    holds(A, b_att(X, Y, active), T),
    not bcs_block(A,Y,T),
    not bna_block(A,Y,T).
	
%% Belief Negation Support Axiom (BNS) by agent
bns_block(A,Y,T):-
    holds(A,b_att(R,Y,active),T),
    not holds(A,b_arg(R,active),T).

holds(A, -b_arg(Y, active), T+1) :-
    arg(X), arg(Y), agent(A), time(T), T < n,
    holds(A, -b_arg(X, active), T),
    holds(A, b_sup(X, Y, active), T),
    not bca_block(A,Y,T),
    not bns_block(A,Y,T).

holds(A, b_arg(Y, inactive), T+1) :-
    arg(X), arg(Y), agent(A), time(T), T < n,
    holds(A, -b_arg(X, active), T),
    holds(A, b_sup(X, Y, active), T),
    not bca_block(A,Y,T),
    not bns_block(A,Y,T).

%% Inertia rules for beliefs by agent
holds(A, b_arg(X, active), T+1) :- holds(A, b_arg(X, active), T), time(T), time(T+1), not holds(A, -b_arg(X, active), T+1), T < n.
holds(A, -b_arg(X, inactive), T+1) :- holds(A, b_arg(X, active), T), time(T), time(T+1), not holds(A, -b_arg(X, active), T+1), T < n.
holds(A, -b_arg(X, active), T+1) :- holds(A, -b_arg(X, active), T), time(T), time(T+1), not holds(A, b_arg(X, active), T+1), T < n.
holds(A, b_arg(X, inactive), T+1) :- holds(A, -b_arg(X, active), T), time(T), time(T+1), not holds(A, b_arg(X, active), T+1), T < n.

%% Inertia rules for beliefs about attacks by agent
holds(A, b_att(X, Y, active), T+1) :- holds(A, b_att(X, Y, active), T), time(T), time(T+1), not holds(A, -b_att(X, Y, active), T+1), T < n.
holds(A, -b_att(X, Y, inactive), T+1) :- holds(A, b_att(X, Y, active), T), time(T), time(T+1), not holds(A, -b_att(X, Y, active), T+1), T < n.
holds(A, -b_att(X, Y, active), T+1) :- holds(A, -b_att(X, Y, active), T), time(T), time(T+1), not holds(A, b_att(X, Y, active), T+1), T < n.
holds(A, b_att(X, Y, inactive), T+1) :- holds(A, -b_att(X, Y, active), T), time(T), time(T+1), not holds(A, b_att(X, Y, active), T+1), T < n.

%% Inertia rules for beliefs about supports by agent
holds(A, b_sup(X, Y, active), T+1) :- holds(A, b_sup(X, Y, active), T), time(T), time(T+1), not holds(A, -b_sup(X, Y, active), T+1), T < n.
holds(A, -b_sup(X, Y, inactive), T+1) :- holds(A, b_sup(X, Y, active), T), time(T), time(T+1), not holds(A, -b_sup(X, Y, active), T+1), T < n.
holds(A, -b_sup(X, Y, active), T+1) :- holds(A, -b_sup(X, Y, active), T), time(T), time(T+1), not holds(A, b_sup(X, Y, active), T+1), T < n.
holds(A, b_sup(X, Y, inactive), T+1) :- holds(A, -b_sup(X, Y, active), T), time(T), time(T+1), not holds(A, b_sup(X, Y, active), T+1), T < n.

%% Dialogue Actions (each action by agent)
% Asserting an attack makes the other agent believe it
holds(B, b_att(X, Y, active), T) :- 
	occurs(A, assert_att(X, Y), T), 
	time(T), agent(A), agent(B), 
	%holds(A, b_att(X, Y, inactive), T), 
	A != B.
	
holds(B, b_arg(X, active), T) :- 
	occurs(A, assert_att(X, Y), T), 
	time(T), agent(A), agent(B), 
	%holds(A, b_att(X, Y, inactive), T), 
	A != B.
	
% Asserting a support makes the other agent believe it
holds(B, b_sup(X, Y, active), T) :- 
	occurs(A, assert_sup(X, Y), T), 
	time(T), agent(A), agent(B), 
	A != B.
	
holds(B, b_arg(X, active), T) :- 
	occurs(A, assert_sup(X, Y), T), 
	time(T), agent(A), agent(B), 
	A != B.

%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
%% Subprogram: (Dis)honesty
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

% Define moves (truthful, bluff, lie) by agent
truthful_move(A, X, T) :- 
	occurs(A, assert_att(X, Y), T), 
	holds(A, b_arg(X, active), T), 
	arg(X), arg(Y), time(T), agent(A).
	
bluff_move(A, X, T) :- 
	occurs(A, assert_att(X, Y), T), 
	not holds(A, b_arg(X, active), T), 
	not holds(A, -b_arg(X, active), T), 
	arg(X), arg(Y), time(T), agent(A).
	
lie_move(A, X, T) :- 
	occurs(A, assert_att(X, Y), T), 
	holds(A, -b_arg(X, active), T), 
	arg(X), arg(Y), time(T), agent(A).

truthful_move(A, X, T) :- 
	occurs(A, assert_sup(X, Y), T), 
	holds(A, b_arg(X, active), T), 
	arg(X), arg(Y), time(T), agent(A).
	
bluff_move(A, X, T) :- 
	occurs(A, assert_sup(X, Y), T), 
	not holds(A, b_arg(X, active), T), 
	not holds(A, -b_arg(X, active), T), 
	arg(X), arg(Y), time(T), agent(A).
	
lie_move(A, X, T) :- 
	occurs(A, assert_sup(X, Y), T), 
	holds(A, -b_arg(X, active), T), 
	arg(X), arg(Y), time(T), agent(A).



%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
%% Subprogram: Belief change
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

% Belief change Inference Rule: Capture the first belief change occurrence
belief_change(A, X, T, belief_to_disbelief) :- 
    arg(X), agent(A),
    holds(A, b_arg(X, active), T),           % Agent A initially believes in X at T
    holds(A, -b_arg(X, active), T+1),        % Agent A disbelieves X at T+1
    time(T), T < n.

belief_change(A, X, T, disbelief_to_belief) :- 
    arg(X), agent(A),
    holds(A, -b_arg(X, active), T),          % Agent A initially disbelieves X at T
    holds(A, b_arg(X, active), T+1),         % Agent A believes in X at T+1
    time(T), T < n.
	
	
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
%% Subprogram: Intent
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

intent(A, B, X, T, K) :-
    agent(A),
    agent(B),
    arg(X),
    time(T),
    time(K),
    T < K,
    holds(A, b_belief(B, b_arg(X, active), K), T),
    A != B.
	

%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
%% Subprogram: Indirect influence
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

% Define belief path (influence chain) via attacks/supports
b_path(B,X,Y,T) :- holds(B, b_att(X,Y,active), T).
b_path(B,X,Y,T) :- holds(B, b_sup(X,Y,active), T).
b_path(B,X,Z,T) :- b_path(B,X,Y,T), b_path(B,Y,Z,T), X != Z, Y != Z.

% Concealment detection
indirect_influence(A, B, P, Q, T) :-
    occurs(A, assert_att(P, R), T),
	agent(A), agent(B), A != B,
    b_path(B, P, Q, T),
    not holds(B, b_att(P, Q, active), T),
    not holds(B, b_sup(P, Q, active), T),
    P != Q.
indirect_influence(A, B, P, Q, T) :-
    occurs(A, assert_sup(P, R), T),
	agent(A), agent(B), A != B,
    b_path(B, P, Q, T),
    not holds(B, b_att(P, Q, active), T),
    not holds(B, b_sup(P, Q, active), T),
    P != Q.

%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
%% Subprogram: Manipulation
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

%successful_manipulation(A, B, X, Tc) :-
%    intent(A, B, X, T1, _),
%    belief_change(B, X, _, _),
%    indirect_influence(A, B, _, X, Tc),
%    agent(A), agent(B), arg(X), time(T1), time(Tc),
%    T1 <= Tc.

successful_manipulation(A, B, X, Tb+1) :-
    intent(A, B, X, Ti, Tb+1),
    belief_change(B, X, Tb, disbelief_to_belief),
    indirect_influence(A, B, P, X, Tc),
    agent(A), agent(B),
    arg(X), arg(P),
    time(Ti), time(Tb), time(Tc), time(Tb+1),
    Ti <= Tb, Tc <= Tb,
    A != B.
