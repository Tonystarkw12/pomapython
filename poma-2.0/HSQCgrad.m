(* HSQC with gradients *)
(* Copyright (c) 2002 by Peter Guntert. All rights reserved. *)

<<Poma2.m

nucleus[1]="I"
nucleus[2]="S"
tau=1/(4 j[1,2])
p1=x
p2=x
p3=y
rec=x
(*
p1= { x,-x, x,-x, x,-x, x,-x}
p2= { x, x,-x,-x, x, x,-x,-x}
p3= { y, y, y, y,-y,-y,-y,-y}
rec={ x,-x,-x, x, x,-x,-x, x}
*)
coupl={{1,2}}

spin[1,z] // 
pulse[90,x,{1}] //
  gradient[G1] //
  delay[tau,coupl] //
pulse[180,x] //
  gradient[G1] //
  delay[tau,coupl] // 
pulse[90,y,{1}] // pulse[90,p1,{2}] //
show["After INEPT"] //
  delay[t1/2,coupl] //
pulse[180,p3,{1}] //
  delay[t1/2,coupl] //
  gradient[G3] //
pulse[90,x,{1}] // pulse[90,p2,{2}] //
  delay[tau,coupl] //
pulse[180,x] //
  delay[tau,coupl] //
  gradient[-G3 g[2]/g[1]] //
receiver[rec] //
dephase //
show["Final"] //
observable

