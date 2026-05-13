(* HSQC *)
(* Copyright (c) 2002 by Peter Guntert. All rights reserved. *)

<<Poma2.m

nucleus[1]="I"
nucleus[2]="S"
tau=1/(4 j[1,2])
p1= { x,-x, x,-x, x,-x, x,-x}
p2= { x, x,-x,-x, x, x,-x,-x}
p3= { y, y, y, y,-y,-y,-y,-y}
rec={ x,-x,-x, x, x,-x,-x, x}
coupl={{1,2}}

spin[1,z] // 
pulse[90,x,{1}] //
  delay[tau,coupl] //
pulse[180,x] //
  delay[tau,coupl] // 
pulse[90,y,{1}] // pulse[90,p1,{2}] //
show["After INEPT"] //
  delay[t1/2,coupl] //
pulse[180,p3,{1}] //
  delay[t1/2,coupl] //
pulse[90,x,{1}] // pulse[90,p2,{2}] //
  delay[tau,coupl] //
pulse[180,x] //
  delay[tau,coupl] //
receiver[rec] //
show["Final"] //
observable

