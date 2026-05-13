# 🎯 POMA 2.0 - 项目总览

## ✅ 配置完成状态

| 项目 | 状态 | 说明 |
|------|------|------|
| ✅ Wolfram Engine | 已安装 | 版本 14.2.1 |
| ✅ 网络许可证 | 已配置 | 清华大学服务器 |
| ✅ 系统路径 | 已添加 | 可直接调用 `WolframKernel` |
| ✅ Python 接口 | 已配置 | wolframclient 可用 |
| ✅ conda 环境 | 已激活 | `wolfram` 环境 |

---

## 📂 项目文件结构

```
poma-2.0/
│
├── 📘 文档
│   ├── 00_START_HERE.md       # ← 你在这里！
│   ├── README_CN.md          # 完整使用指南
│   └── SCRIPTS_GUIDE.md     # 脚本选择指南
│
├── 🐍 Python 运行脚本
│   ├── quick_run.py               # [推荐] 快速 REPL
│   ├── run_poma_interactive.py   # 详细演示版
│   ├── run_poma_beautiful.py     # 美化输出版
│   └── run_poma_v2.py          # 基础版本
│
├── 📐 Wolfram 脚本
│   └── run_poma.wls          # 纯 Wolfram 语言
│
├── 📦 POMA 核心文件
│   ├── Poma2.m               # 主包
│   ├── 3QF-COSY.m           # 示例：3QF-COSY
│   ├── HSQC.m               # 示例：HSQC (相位循环)
│   └── HSQCgrad.m           # 示例：HSQC (梯度)
│
└── 📄 其他
    ├── LICENSE               # 许可证
    └── README               # 原始说明
```

---

## 🚀 快速开始（3 步）

### 步骤 1: 激活环境

```bash
conda activate wolfram
```

### 步骤 2: 进入项目目录

```bash
cd /home/tony/NMRAI/poma-2.0
```

### 步骤 3: 选择脚本运行

```bash
# 选项 A: 快速测试（推荐新手）
python quick_run.py

# 选项 B: 详细演示
python run_poma_interactive.py

# 选项 C: 美化输出
python run_poma_beautiful.py
```

---

## 📋 脚本选择指南

### 我想要...

| 需求 | 使用脚本 | 命令 |
|------|---------|--------|
| 快速测试代码片段 | `quick_run.py` | `python quick_run.py` |
| 学习 NMR 序列 | `run_poma_interactive.py` | `python run_poma_interactive.py` |
| 漂亮的输出展示 | `run_poma_beautiful.py` | `python run_poma_beautiful.py` |
| 使用 Mathematica 语法 | `run_poma.wls` | `WolframKernel -run run_poma.wls` |

---

## 💡 使用示例

### 示例 1: 快速测试（5 秒上手）

```bash
$ python quick_run.py
>>> pulse[90,x][spin[1,z]]
📤 -I1y

>>> delay[0.1][%]
📤 -(I1y*Cos[0.1 w[1]]) + I1x*Sin[0.1 w[1]]

>>> quit
```

### 示例 2: HSQC 序列仿真

```bash
$ python run_poma_beautiful.py
请选择 (1-3): 2

# 自动显示：
# ✅ 参数设置
# ✅ 每一步的状态变化
# ✅ 最终可观测信号
# ✅ 升降算符表示
```

---

## 🔧 系统配置信息

### Wolfram Engine
- **版本:** 14.2.1
- **路径:** `/home/tony/wolfram`
- **可执行文件:** `/home/tony/wolfram/Executables/`

### 网络许可证
- **服务器:** `mathematica.tsinghua.edu.cn`
- **配置文件:** `~/.Wolfram/Licensing/mathpass`
- **状态:** ✅ 已激活

### Python 环境
- **环境名:** `wolfram`
- **包:** `wolframclient 1.1.7`
- **内核路径:** 已配置

### 系统路径
```bash
# 已添加到 ~/.zshrc
export PATH=/home/tony/wolfram/Executables:$PATH

# 现在可以直接使用：
WolframKernel
wolfram
wolframscript
```

---

## 📚 常用 POMA 命令

```wolfram
(* 脉冲 *)
pulse[90, x]              (* 90度 x 脉冲，所有自旋 *)
pulse[90, x, {1}]         (* 仅作用于自旋 1 *)

(* 延迟 *)
delay[0.1]               (* 仅化学位移演化 *)
delay[0.1, {{1,2}}]     (* 包含 J 耦合 *)

(* 参数 *)
j[1,2] = 140             (* 设置耦合常数 Hz *)
w[1] = 500               (* 设置拉莫尔频率 MHz *)

(* 输出 *)
observable[sigma]          (* 提取可观测磁化 *)
raiselower[sigma]          (* 转为升降算符 *)

(* 帮助 *)
?commands                 (* 列出所有命令 *)
?pulse                    (* pulse 的详细说明 *)
```

---

## 🎓 学习路径

### 初学者
1. 阅读 `README_CN.md` 了解基础
2. 运行 `quick_run.py` 测试简单命令
3. 尝试 `run_poma_interactive.py` 查看示例

### 进阶用户
1. 使用 `run_poma_beautiful.py` 研究序列
2. 修改脚本参数进行实验
3. 查看 `3QF-COSY.m`, `HSQC.m` 等示例文件

### 高级用户
1. 基于 `NMRSimulator` 类开发自己的工具
2. 集成到自动化工作流
3. 参考原始论文深入理解

---

## 🐛 故障排除

### 问题: 找不到 WolframKernel
```bash
# 解决方案：重新加载配置
source ~/.zshrc
which WolframKernel
```

### 问题: 许可证错误
```bash
# 检查配置
cat ~/.Wolfram/Licensing/mathpass
# 应该显示: !mathematica.tsinghua.edu.cn
```

### 问题: Python 无法连接
```bash
# 检查环境变量
echo $WOLFRAM_LICENSE_SERVER
# 如果为空，手动设置
export WOLFRAM_LICENSE_SERVER=mathematica.tsinghua.edu.cn
```

---

## 📞 获取帮助

- **POMA 原始论文:** Güntert et al., J. Magn. Reson. A 101, 103-105 (1993)
- **Wolfram 文档:** https://reference.wolfram.com/
- **本项目的 README:** `README_CN.md`
- **脚本指南:** `SCRIPTS_GUIDE.md`

---

## ✨ 功能总结

你现在拥有：

- ✅ 完整配置的 POMA 2.0 环境
- ✅ 4 个不同的运行脚本（适合不同场景）
- ✅ 清晰的使用文档和指南
- ✅ 交互式 REPL 用于快速测试
- ✅ 详细的示例演示（HSQC、COSY 等）
- ✅ 美化的输出显示

**开始探索 NMR 脉冲序列仿真的世界吧！** 🧬⚡

---

**创建日期:** 2026-02-11  
**版本:** POMA 2.0  
**维护:** Tony
