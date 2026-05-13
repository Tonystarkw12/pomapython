(* POMA 2.0 运行脚本 *)

Print["============================================================"];
Print["POMA 2.0 - NMR Product Operator Formalism"];
Print["============================================================"];
Print[""];

(* 设置目录 *)
SetDirectory[Directory[]];
Print["当前目录: ", Directory[]];
Print[""];

(* 加载 POMA 包 *)
Print["正在加载 Poma2.m..."];
<<Poma2`
Print["✓ POMA 包加载成功!"];
Print[""];

(* 显示帮助信息 *)
Print["============================================================"];
Print["POMA 命令帮助"];
Print["============================================================"];
?commands
Print[""];

(* 示例 1: 简单的脉冲序列 *)
Print["============================================================"];
Print["示例 1: 简单的 90度 x 脉冲"];
Print["============================================================"];

Print["\n1. 初始状态: spin[1,z]"];
sigma0 = spin[1,z];
Print["   ", sigma0];

Print["\n2. 应用 90度 x 脉冲..."];
sigma1 = pulse[90, x][sigma0];
Print["   ", sigma1];

Print["\n3. 应用延迟..."];
sigma2 = delay[0.1, {{1,2}}][sigma1];
Print["   ", sigma2];

Print["\n4. 转换为升降算符表示:"];
sigma3 = raiselower[sigma2];
Print["   ", sigma3];

Print["\n5. 获取可观测磁化:"];
obs = observable[sigma3];
Print["   ", obs];

(* 示例 2: HSQC 类型的序列 *)
Print["\n============================================================"];
Print["示例 2: 异核相关实验 (HETCOR) 脉冲序列"];
Print["============================================================"];

Print["\n设置参数:"];
Print["  j[1,2] = 140 Hz (H-X 耦合常数)"];
j[1,2] = 140;
Print["  w[1] = 500 MHz (1H 频率)"];
w[1] = 500;
Print["  w[2] = 50 MHz (X 核频率)"];
w[2] = 50;

Print["\n初始状态:"];
sigma = spin[1,z] spin[2,z];
Print["  ", sigma];

Print["\n脉冲序列:"];
Print["  1. 90度 x 脉冲作用于 1H"];
sigma = pulse[90, x, {1}][sigma];
Print["     ", sigma];

Print["\n  2. 演化 1/(4J)"];
sigma = delay[1/(4*140), {{1,2}}][sigma];
Print["     ", sigma];

Print["\n  3. 180度 x 脉冲作用于所有自旋"];
sigma = pulse[180, x][sigma];
Print["     ", sigma];

Print["\n  4. 演化 1/(4J)"];
sigma = delay[1/(4*140), {{1,2}}][sigma];
Print["     ", sigma];

Print["\n  5. 90度 y 脉冲作用于 X 核"];
sigma = pulse[90, y, {2}][sigma];
Print["     ", sigma];

Print["\n最终可观测信号:"];
final = observable[sigma];
Print["  ", final];

(* 转换为升降算符表示 *)
Print["\n升降算符表示:"];
final_rl = raiselower[sigma];
Print["  ", final_rl];

Print["\n============================================================"];
Print["运行完成!"];
Print["============================================================"];
Print[""];
Print["提示:"];
Print["  - 使用 ?command 获取具体命令的帮助"];
Print["  - 示例文件: 3QF-COSY.m, HSQC.m, HSQCgrad.m"];
Print["  - 更多信息请查阅 README"];
