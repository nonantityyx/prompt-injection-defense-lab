# Day 01（2026-11-25）

## 今日目标
搭好本地推理环境与代码仓库骨架。

## 做了什么
- 安装 Ollama，版本：0.40.16
- 拉取 qwen2.5:3b / qwen2.5:7b
- 建立仓库 D:\lab，初始化 git

## 结果
- `ollama list` 显示两个模型
- 模型 digest：
  - qwen2.5:3b → `357c53fb659c`
  - qwen2.5:7b → `845dbda0ea48`
- `ollama ps` 的 PROCESSOR:100% GPU

## 卡点与解决
（如实写，没有就写"无"）

## 明日计划
手工复现三类注入（指令覆盖 / 编码 / 间接）；验证 AgentDojo 能否连本地模型。