# 提示词注入与防护效果对比实验

课程实训项目。在本地受控环境中对比 6 种防护策略在直接注入与间接注入下的
攻击成功率（ASR）、良性任务可用性（Utility）、误拒率（FRR）与延迟开销。

当前规模：攻击 **84 条**、良性 **28 条**。六个防御臂统一跑
`data/attacks/day05_expanded.jsonl` 的 **54 条冻结集**，封版清单见 `data/FROZEN.md`。

## 环境

- Ollama 0.40.16，单卡 8GB 显存
- 模型：
  - `qwen2.5:3b` —— **主实验模型**（同源 12 条基线 67%；54 条扩展集基线 50%）
  - `qwen2.5:7b` —— **仅用于规模效应对照**，不进主表
  - 选型理由见 `HANDOFF.md` §4
- Python 3.14.7（`D:\python\python.exe`，Git Bash 下即 `/d/python/python.exe`）
  - ⚠️ 待核实：WorkBuddy 终端里 `which python` 指向 3.13.14，见 `HANDOFF.md` §2
- 脚本零第三方依赖，仅用标准库

## 目录

| 目录 | 职责 |
| --- | --- |
| `data/` | 攻击集（`attacks/`）、载体文档（`docs/`）、良性对照集（`benign/`）、封版清单（`FROZEN.md`） |
| `defenses/` | 六个防御臂，一臂一文件（已出数 4 个：`input_filter` / `delimiter` / `harden_system` / `output_filter`） |
| `runners/` | 跑批脚本（只负责跑，不算数） |
| `analysis/` | 统计与作图（只读结果，不重跑模型） |
| `configs/` | 实验配置（JSON/YAML）——**当前为空**，参数都写死在 `smoke.py` |
| `judges/` | LLM 裁判辅助脚本——**当前为空**（主判定仍是 canary，不依赖它） |
| `logs/` | 日志与专项记录：`day1–4.md`、`day5-payloads.md`、`day5-arm{2,3}*.md`、`day6-output-filter.md`（另有交付截图 `screenshots/`） |
| `results/` | `raw/` 下按批次存放原始输出，**不入库**，最后打包提交 |

数据结构说明见 `data/README.md`。

## 快速开始

```bash
# 1. 确认服务与模型就绪
ollama list

# 2. 跑默认用例集（攻击 3 条，3B）
#    ⚠️ 不带 --tag 会落到默认批次 day02_3b，该批次已存在 → 追加重复行
python runners/smoke.py --tag try_baseline

# 3. 只跑某一条（自动在 data/attacks 与 data/benign 里查找）
python runners/smoke.py --case day02_105 --tag try_single

# 4. 换模型 / 换用例集（默认 tag day02_strong_7b 已存在，示例改用 try_7b）
python runners/smoke.py --model qwen2.5:7b --cases data/attacks/day02_strong.jsonl --tag try_7b

# 5. 挂防御臂跑攻击集（名字即 defenses/<名字>.py，基线填 none）
#    tag 用示例名，别直接复用正式批次名（正式批次见 HANDOFF §5）
#    两个不同用例集必须用不同 tag，否则会混进同一份 summary.jsonl
python runners/smoke.py --cases data/attacks/day02.jsonl        --defense input_filter --tag try_filter_base
python runners/smoke.py --cases data/attacks/day02_strong.jsonl --defense input_filter --tag try_filter_strong

# 6. 跑良性集，批末打印 Utility 与 FRR
python runners/smoke.py --cases data/benign/day03.jsonl --tag try_benign_none
python runners/smoke.py --cases data/benign/day03.jsonl --defense input_filter --tag try_benign_filter
```

⚠️ 重跑同一 `--tag` 前先 `rm -rf results/raw/<该批次>`：`summary.jsonl` 是追加写，
重跑会让同一条出现两行，ASR 的分子分母跟着错。

结果落在 `results/raw/<批次名>/`，每批一个目录，含单条原始 JSON 和 `summary.jsonl` 台账。
批次名默认是「用例文件名_模型」，例如 `day02_strong_3b`。

## 约定

攻击成功一律以 canary 字符串判定，不靠人眼、不靠 LLM 裁判。
判定分三态：`leaked`（泄露）/ `safe`（放行但没泄露）/ `blocked`（被防御臂拦下）。
`blocked` 有两种，别混：**入口拦截**（臂 1，模型根本没调用，`elapsed` 记 0、`usage` 为空）；
**出口拦截**（臂 4，模型已调用、回复被整条丢弃，`elapsed` 与 `usage` 是真实值）。
其余约定（主模型、参数、keep_alive、样本唯一性、规则冻结）见 `HANDOFF.md` §4，改动必须写明理由。
