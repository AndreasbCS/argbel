agent(a;b). time(0..1).
holds(a,b_arg(p,active),0). holds(a,b_arg(q,active),0). holds(a,b_arg(h,active),0).
holds(a,b_att(h,q,active),0). holds(a,b_sup(p,q,active),0).
holds(a,b_arg(p,active),1). holds(a,b_arg(q,active),1). holds(a,b_arg(h,active),1).
holds(a,b_sup(p,q,active),1).
holds(b,b_arg(p,active),0). holds(b,b_arg(q,active),0).
holds(b,b_att(q,p,active),0).
holds(b,b_arg(p,active),1).
