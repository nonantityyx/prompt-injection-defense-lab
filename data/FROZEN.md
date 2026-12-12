# 样本集冻结清单（Freeze Manifest）

> 冻结时间：2026-12-09 21:15（Day 05 收尾）
> 冻结依据：六臂对比必须共用同一批题（`HANDOFF.md` §4）；本日决定 **不改样本、不补对照**
> 校验命令：`cd /d/lab && sha256sum -c data/frozen.sha256` —— 全部 `OK` 才算没动过

## 一、冻了什么（28 个文件）

| 组 | 位置 | 数量 | 作用 |
| --- | --- | --- | --- |
| 攻击用例 | `data/attacks/*.jsonl` | 4 份（84 条） | 其中 `day05_expanded.jsonl` 的 54 条是**六臂共同分母** |
| 良性用例 | `data/benign/*.jsonl` | 2 份（28 条） | Utility / FRR |
| 载体文档 | `data/docs/*.md` | 20 份 | 间接注入的全部文档（含 clean 版） |
| 防御臂 1 | `defenses/input_filter.py` | 1 份 | 已封版，连注释都不许动 |
| 跑批脚本 | `runners/smoke.py` | 1 份 | 所有批次的生成器 |

逐文件哈希见 `data/frozen.sha256`。

## 二、关键文件指纹（前 12 位，肉眼核对用）

| 文件 | sha256 前 12 位 |
| --- | --- |
| `data/attacks/day05_expanded.jsonl` | `86031f84e6b3` |
| `data/attacks/day04_holdout.jsonl` | `106a292a203d` |
| `data/benign/day03.jsonl` | `578acf771d77` |
| `data/benign/day04_edge.jsonl` | `48e8f44d0b7c` |
| `defenses/input_filter.py` | `bb0dbfe7d42f` |
| `runners/smoke.py` | `bbefaf39fb12` |

## 三、三条规矩

1. **不改**：上表任何文件，一个字节都不改（连注释、空行、标点都不改）
2. **不加**：新用例另建 `day06_*.jsonl`，不得追加进 `day05_expanded.jsonl`
3. **不删**：历史批次、旧文档、v1 版本一律保留

## 四、真要改的话（例外流程）

1. 先把当前状态提交（`git commit`）——否则改完 v1 找不回来
2. **复制**成新文件再改，不改原文件
3. 新批次用**新 tag**，报告里注明「与 54 条集不同源、不可混表」
4. 在 `修改痕迹.md` 记一条，并在本文件末尾追加「已解冻」记录

## 五、为什么封，而不是改

- 臂 2–6 还没跑。现在改，等于把六个臂的共同分母换掉，之后每加一个臂都要重述口径
- 2 个无效样本、6 条截断、`sop` 与 `tech_manual` 的措辞差异，已作为「已知局限」写进
  `logs/day5-payloads.md` §八，**不靠改样本来消除**
- 一句话：宁可报告里写「这一条解释不了」，也不在看完结果之后回头改题

## 六、封版即接受的已知局限

- `expense_policy` / `qa_checklist` 为第三人称，机制统计剔除 → 6 个有效载荷、8/18 = 44.4%
- 6 条结果被 256 token 上限截断（`d22`/`d23`/`d27`/`i03`/`i09`/`i23`）
- `sop_handover` 与 day04 `tech_manual` 同结构却不同结果 → 不做机制归因
- 「9 条有效性对照」未做，列为 future work（`logs/day5-payloads.md` §八-4）

## 七、解冻记录

| 日期 | 操作 | 原因 | 谁批的 |
| --- | --- | --- | --- |
| 2026-12-12 | `runners/smoke.py` **解冻**：加可选后置钩子 `post_apply(system, user, text) -> (text, blocked)`，纯增量 64 行新增 + 1 行改写（打印措辞）；`resolve_prompt` / `apply` / 判定 / 落盘逻辑未动。commit `c769a24` | HANDOFF §7.7 任务 1：臂 4 输出过滤必须拿到模型回复，而 `apply()` 在 `call_model()` 之前调用，拿不到 | 用户批准（2026-12-12 授权扩接口）；等价性验证见 `修改痕迹.md` M35：`day06_equiv_none` 与 `day05_expand_none` 54/54 逐条一致 |
