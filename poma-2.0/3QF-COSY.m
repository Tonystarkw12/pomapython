(* 3QF-COSY *)
(* Copyright (c) 2002 by Peter Guntert. All rights reserved. *)

<<Poma2.m

spin[1,z] // 
pulse[ 90,{0,Pi/3,2 Pi/3,Pi,4 Pi/3,5 Pi/3}]  // 
  delay[t,{{1,2},{1,3}}] //
pulse[ 90,{0,Pi/3,2 Pi/3,Pi,4 Pi/3,5 Pi/3}]  //
pulse[ 90,{x,   x,     x, x,     x,     x}]  // 
receiver[ {x,  -x,     x,-x,     x,    -x}]  //
observable

