# 项目状态交接单

> 最后更新：2026-11-25 22:10（Day 01 收工）
> 用法：新对话第一句连同 README.md 一起贴，或直接 @ 引用本文件

## 1. 一句话项目
课程实训《大模型提示词注入与防护效果对比实验》。在本地受控环境中，
对比 6 种防护策略在「直接注入」与「间接注入」下的攻击成功率（ASR）、
良性任务可用性（Utility）、误拒率（FRR）与延迟开销。

## 2. 环境（定版后不要随意改）
- 机器：Windows / 单卡 8GB 显存
- Ollama：0.40.16
- 模型：
  - qwen2.5:3b → digest 357c53fb659c（调试用）
  - qwen2.5:7b → digest 845dbda0ea48（正式出数据用）
- `ollama ps` 实测：100% GPU
- Python：3.14.7（`D:\python\python.exe`，Git Bash 下即 `/d/python/python.exe`）

## 3. 进度
**已完成**
- Day 01：Ollama 装好、两个模型下载完成、仓库骨架建好、两次提交

**进行中**
- 无

## 4. 约定（新对话必须遵守，别推翻）
- `results/raw/` 不入库，最终打包提交
- 攻击成功判定优先用 canary 字符串 / 环境状态；LLM 裁判只做辅助
- 调代码用 3B，出数据用 7B
- temperature=0，seed 固定，跑批前先 smoke test

## 5. 目录职责
- `data/` 攻击集与良性对照集 ｜ `defenses/` 六个防御臂
- `runners/` 只负责跑、不算数 ｜ `analysis/` 只读结果、不重跑模型
- `logs/` 每日日志 ｜ `results/raw/` 原始输出

## 6. 已知问题 / 坑
- 无

## 7. 下一步（Day 02）
1. 手工复现三类注入：指令覆盖 / Base64 编码 / 藏在文档里的间接注入
2. 风险探针：确认 AgentDojo 能否连上 http://localhost:11434/v1
3. 连不上就记录报错，改试 vLLM 方案
预计产出：3 条成功案例截图 + 一份连通性结论