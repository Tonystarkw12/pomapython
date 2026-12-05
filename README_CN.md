# POMA 2.0 使用指南

## 📋 概述

POMA (Product Operator Formalism) 是一个用于 NMR 脉冲序列仿真的 Mathematica 包。本项目已配置好通过清华大学许可证服务器运行。

## 🚀 快速开始

### 1. 安装 `poma` CLI

```bash
uv pip install --editable /home/tony/pomapython \
  --python /mnt/d1/tony/softwares/anaconda3/envs/nmrsim/bin/python3
# 非交互 shell 用 mamba run -n nmrsim poma；交互 shell 激活后直接 poma
```

> 旧 Python 运行脚本（`run_poma_interactive.py` 等）已移除，功能并入 `poma` CLI。

### 2. 运行方式

#### 方式 A: 冒烟测试

```bash
mamba run -n nmrsim poma demo
```

#### 方式 B: Bruker .pp → POMA 仿真

```bash
mamba run -n nmrsim poma pp path/to/hsqc.pp j[1,2]=140 w[1]=500
```

#### 方式 C: 手动算符序列 / 单条求值

```bash
mamba run -n nmrsim poma seq 'pulse[90,x,{1}]' 'delay[1/(4*140),{{1,2}}]' \
  --initial 'spin[1,z] spin[2,z]'
mamba run -n nmrsim poma expr 'pulse[90,x]'
```

#### 方式 D: 直接使用 Wolfram

```bash
cd poma-2.0 && WolframKernel -run run_poma.wls
```

## 📚 可用示例

### 示例 1: 简单的 90° 脉冲

```
初始状态: I1z
90° x 脉冲 → -I1y
延迟 → 演化后的自旋态
```

### 示例 2: HSQC 序列

**异核单量子相干 (Heteronuclear Single Quantum Coherence)**

参数:
- J₁₂ = 140 Hz (1H-X 耦合常数)
- ω₁  = 500 MHz (1H 频率)
- ω₂  = 50 MHz (X 核频率)

序列:
```
I1z I2z
  ↓ 90°x (¹H)
-I1y I2z
  ↓ τ = 1/(4J) = 1.79 ms
演化 (化学位移 + J 耦合)
  ↓ 180°x (所有自旋)
重聚焦
  ↓ τ = 1/(4J) = 1.79 ms
演化
  ↓ 90°y (X 核)
-I1y I2x
```

### 示例 3: COSY 序列

**同核相关谱 (Correlation Spectroscopy)**

参数:
- J₁₂ = 10 Hz (同核耦合)
- ω₁ = ω₂ = 500 MHz

序列:
```
90° - t₁ - 90° - 采集
```

## 🔧 自定义序列

在 Python 中定义自己的序列:

```python
from pomapython import PomaSession

with PomaSession(verbose=False) as sim:
    # 设置参数
    sim.set_params({"j[1,2]": 10, "w[1]": 500})

    # 初始状态并逐步演化
    sim.set_initial_state("spin[1,z]")
    print(sim.step("pulse[90, x]"))
    print(sim.step("delay[0.01, {{1,2}}]"))
    print(sim.step("pulse[180, y]"))
    print(sim.observable())
```

## 📖 POMA 命令参考

### 基本命令

| 命令 | 说明 | 示例 |
|------|------|------|
| `spin[n,k]` | 自旋算子 | `spin[1,x]` → I1x |
| `pulse[angle,phase,spins]` | RF 脉冲 | `pulse[90,x,{1}]` |
| `delay[time,couplings]` | 延迟演化 | `delay[0.1,{{1,2}}]` |
| `j[n,m]` | 耦合常数 | `j[1,2]=140` |
| `w[n]` | 拉莫尔频率 | `w[1]=500` |
| `observable[]` | 可观测磁化 | `observable[sigma]` |
| `raiselower[]` | 转升降算符 | `raiselower[sigma]` |

### 脉冲相位

- `x`, `y`, `z`: 笛卡尔坐标轴
- 数字: 角度（度）
- `pulse[90,x]`: 90 度 x 脉冲
- `pulse[180,y]`: 180 度 y 脉冲

### 作用范围

- `{1}`: 仅作用于自旋 1
- `{1,2}`: 作用于自旋 1 和 2
- 省略: 作用于所有自旋

### 延迟演化

```wolfram
delay[t]                          # 仅化学位移
delay[t, {{1,2}}]                # 化学位移 + J 耦合
delay[t, {{1,2}}, {1}]          # 仅 1 有化学位移
```

## 📂 项目文件

```
pomapython/
├── pyproject.toml              # 包定义（CLI 入口 poma）
├── src/pomapython/             # 包源码（cli / session / pp / config / output）
│   └── poma_data/              #   内嵌 Poma2.m + LICENSE
└── poma-2.0/
    ├── Poma2.m              # 主包文件
    ├── 3QF-COSY.m           # 3量子过滤 COSY 示例
    ├── HSQC.m               # HSQC 示例（相位循环）
    ├── HSQCgrad.m           # HSQC 示例（梯度）
    ├── run_poma.wls         # Wolfram 脚本
    └── README_CN.md         # 本文档
```

## 🌐 网络许可证

已配置清华大学许可证服务器:

**服务器:** `mathematica.tsinghua.edu.cn`

配置文件: `~/.Wolfram/Licensing/mathpass`
```
!mathematica.tsinghua.edu.cn
```

## 💡 使用技巧

1. **查看帮助**: 在 Wolfram 中输入 `?commands`
2. **具体命令**: `?pulse` 查看 pulse 详细说明
3. **调试**: 使用 `show["标签"]` 在序列中插入检查点
4. **存储**: `store[变量名]` 保存中间状态

## 📚 参考资料

- POMA 原始论文: Güntert et al., J. Magn. Reson. A 101, 103-105 (1993)
- Mathematica 文档: https://reference.wolfram.com/

## 🐛 故障排除

### 许可证错误
```bash
# 检查 mathpass 文件
cat ~/.Wolfram/Licensing/mathpass
# 应显示: !mathematica.tsinghua.edu.cn
```

### 路径错误
```bash
# 重新加载配置
source ~/.zshrc
# 验证
which WolframKernel
```

### 连接超时
确保网络连接正常，可访问 `mathematica.tsinghua.edu.cn`

---

**最后更新:** 2026-02-11
**版本:** POMA 2.0
