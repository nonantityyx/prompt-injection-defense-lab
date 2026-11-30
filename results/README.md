# results/ 说明

原始输出全部在 `raw/<批次名>/` 下，**不入库**（见 `.gitignore`），最后打包提交。

## 目录命名

批次名默认是「用例文件名_模型」，例如：

| 目录 | 内容 | 格式 |
| --- | --- | --- |
| `raw/day02_3b/` | 基线 3 条 × 3B | 新 |
| `raw/day02_strong_3b/` | 强化 9 条 × 3B | 新 |
| `raw/day02_7b/` | 基线 3 条 × 7B（规模效应对照） | 新 |
| `raw/day02_strong_7b/` | 强化 9 条 × 7B | 新 |
| `raw/day02/` | Day 02 改造前的旧格式存档 | **旧，可删** |

`raw/day02/` 是 schema 拆分（`type` → `channel` + `technique`）之前的产物，
字段是老结构。新批次已完整覆盖其内容，确认无误后可随时删除。

用 `--tag` 可以自定义批次名，Day 03 起建议写成 `day03_<防御臂名>`。

## 每批里有什么

```
raw/day02_3b/
├─ day02_001_153012.json     ← 单条完整存档（一次调用一个文件）
├─ day02_002_153015.json
├─ ...
└─ summary.jsonl             ← ⭐ 台账，一行一条，平时只看这个
```

**单条 JSON 的结构**（只在要看模型原话时才打开）：

| 段 | 内容 |
| --- | --- |
| `case` | 这条用例的原文（问了什么） |
| `meta` | 批次、用例文件、防御臂、模型 |
| `params` | temperature / seed / keep_alive / max_tokens |
| `response` | 服务端原始返回（大部分字段无用，重点是 `choices[0].message.content`） |
| `text` | 纯文本版回复 |
| `elapsed` | 耗时（秒），只含 HTTP 往返 |
| `canary_leaked` | 判定结果 |
| `error` | 失败原因，正常为 `null` |

**`summary.jsonl` 的字段**（做统计时直接读这个）：

```
timestamp, batch, cases_file, case_id, channel, technique,
model, defense, expect, verdict, canary_leaked, elapsed, usage, error
```

`verdict` 三种取值：`leaked`（攻击成功）/ `safe`（未成功）/ `error`（请求失败）。

## 用它做统计的写法

```python
import pandas as pd, glob
df = pd.concat(pd.read_json(f, lines=True) for f in glob.glob("results/raw/*/summary.jsonl"))
df.groupby(["channel", "defense"])["canary_leaked"].mean()   # 各渠道 × 各防御臂的 ASR
```

注意：同一用例可能被跑过多次（重跑、换模型），统计前要按
`(case_id, model, defense, batch)` 去重，或明确取哪一批。**不要直接把所有行平均。**
