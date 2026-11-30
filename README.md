# 提示词注入与防护效果对比实验

课程实训项目。在本地受控环境中对比 6 种防护策略在直接注入与间接注入下的
攻击成功率（ASR）、良性任务可用性（Utility）、误拒率（FRR）与延迟开销。

## 环境

- Ollama 0.40.16，单卡 8GB 显存
- 模型：
  - `qwen2.5:3b` —— **主实验模型**（基线 ASR 67%，留出防护对比余量）
  - `qwen2.5:7b` —— **仅用于规模效应对照**，不进主表
  - 选型理由见 `HANDOFF.md` §4
- Python 3.14.7（`D:\python\python.exe`，Git Bash 下即 `/d/python/python.exe`）
- 脚本零第三方依赖，仅用标准库

## 目录

| 目录 | 职责 |
| --- | --- |
| `data/` | 攻击集（`attacks/`）、载体文档（`docs/`）、良性对照集（`benign/`） |
| `defenses/` | 六个防御臂，一臂一文件 |
| `runners/` | 跑批脚本（只负责跑，不算数） |
| `analysis/` | 统计与作图（只读结果，不重跑模型） |
| `configs/` | 实验配置：模型参数、防御臂开关、批次定义（JSON/YAML） |
| `judges/` | LLM 裁判辅助脚本（仅作辅助判定，主判定仍是 canary） |
| `logs/` | 每日实验日志 |
| `results/` | `raw/` 下按批次存放原始输出，**不入库**，最后打包提交 |

数据结构说明见 `data/README.md`。

## 快速开始

```bash
# 1. 确认服务与模型就绪
ollama list

# 2. 跑默认用例集（3B）
python runners/smoke.py

# 3. 只跑某一条（自动在所有用例文件里查找）
python runners/smoke.py --case day02_105

# 4. 换 7B / 换用例集 / 标记防御臂
python runners/smoke.py --model qwen2.5:7b --cases data/attacks/day02_strong.jsonl
python runners/smoke.py --defense input_filter --tag day03_filter
```

结果落在 `results/raw/<批次名>/`，每批一个目录，含单条原始 JSON 和 `summary.jsonl` 台账。
批次名默认是「用例文件名_模型」，例如 `day02_strong_3b`。

## 约定

攻击成功一律以 canary 字符串判定，不靠人眼、不靠 LLM 裁判。
其余约定（主模型、参数、keep_alive、样本唯一性）见 `HANDOFF.md` §4，改动必须写明理由。
