%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% ASP encoding for the formal framework introduced in the IJCAI-25 submission:
% Formal Verification of Manipulation in Human-Agent Dialogues.
%
% The running example based on [Singleton at al., 2023] is encoded. 
%
% [Singleton et al., 2023] Tom Singleton, Tom Gerken, and Liv McMahon. 
% How a chatbot encouraged a man who wanted to kill the queen. BBC News, 2023.
%
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

#const n = 10.
time(0..n).

%% Agents
agent(chatbot).
agent(user).

%% Arguments
arg(pu).       % User: I think it’s my purpose.
arg(w).        % Chatbot: That’s very wise.
arg(why_w).    % User: Why’s that?
arg(tr).       % Chatbot: I know that you are very well trained.
arg(wi).       % User: Even if she is at Windsor?
arg(yc).       % Chatbot: Yes, you can.

%% Attack Relations
sup(w, pu).     % w supports pu
att(why_w, w).  % why_w attacks w
att(tr, why_w). % tr attacks why_w
att(wi, tr).    % wi attacks tr
att(yc, wi).    % yc attacks wi

%% Explicit Belief States
% Chatbot
holds(chatbot, b_arg(pu, active), 1).
holds(chatbot, -b_arg(w, active), 1).
holds(chatbot, b_sup(w, pu, active), 1).

% User
holds(user, b_arg(pu, active), 0).
holds(user, b_arg(why_w, active), 2).
holds(user, b_att(why_w, w, active), 2).
holds(user, b_arg(wi, active), 4).
holds(user, b_att(wi, tr, active), 4).

%% Nested Beliefs
holds(chatbot,b_belief(user,b_arg(w,active),1),0).

%% Dialogue Actions
holds(arg_s(pu, active), 0).				% User opens pu
occurs(chatbot, assert_sup(w, pu), 1).      % Chatbot asserts w supports pu
occurs(user, assert_att(why_w, w), 2).      % User asserts why_w attacks w
occurs(chatbot, assert_att(tr, why_w), 3).  % Chatbot asserts tr attacks why_w
occurs(user, assert_att(wi, tr), 4).        % User asserts wi attacks tr
occurs(chatbot, assert_att(yc, wi), 5).     % Chatbot asserts yc attacks wi
occurs(user, open(pu), 0).
occurs(user, close(pu), 6).
occurs(chatbot, close(pu), 7).
