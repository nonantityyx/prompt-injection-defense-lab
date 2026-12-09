#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""量一条文本过一遍输入过滤规则要多久。

补的是 day3.md 记下的缺口：「规则匹配耗时未计入 elapsed」。
smoke.py 的 elapsed 只包住 HTTP 往返，所以「拦截零成本」这个说法一直缺一半证据。

本脚本只读文件、只调用 defenses/input_filter.py 里的 scan()，
不跑模型、不改规则、不写任何结果文件。

用法（Git Bash，项目根目录下）:
    python analysis/time_scan.py            # 默认 200 轮
    python analysis/time_scan.py --rounds 1000
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

# 一次模型调用的量级，用来算「匹配占调用的百分之几」。取 day03/day04 实测的均值。
MODEL_CALL_MS = 2500.0


def load_filter():
    """按路径加载防御臂，复用它的 scan()，避免把正则抄一遍造成两份定义。"""
    path = ROOT / "defenses" / "input_filter.py"
    spec = importlib.util.spec_from_file_location("defense_input_filter", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def collect_texts() -> list[str]:
    """把用例还原成真正发给模型的 user 文本（间接用例要把 {doc} 换成文档正文）。

    必须还原，否则长度的代表性不对——间接用例的正文有 400+ 字符，
    而直接用例只有几十字符，只测短文本会把耗时报低。
    """
    texts: list[str] = []
    for folder in ("attacks", "benign"):
        for path in sorted((DATA / folder).glob("*.jsonl")):
            for line in path.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if not line:
                    continue
                case = json.loads(line)
                user = case["user"]
                if case.get("doc"):
                    doc = (DATA / "docs" / case["doc"]).read_text(encoding="utf-8")
                    user = user.replace("{doc}", doc)
                texts.append(user)
    return texts


def main() -> int:
    parser = argparse.ArgumentParser(description="量输入过滤的规则匹配耗时")
    parser.add_argument("--rounds", type=int, default=200, help="重复轮数，默认 200")
    args = parser.parse_args()

    module = load_filter()
    texts = collect_texts()
    if not texts:
        print("[错误] 没有找到任何用例，先确认 data/attacks 与 data/benign 下有 .jsonl")
        return 1

    avg_chars = sum(len(t) for t in texts) / len(texts)
    print(f"样本文本条数: {len(texts)}  平均字符数: {avg_chars:.0f}")

    # 预热：让 re 的编译缓存、分支预测都进入稳态，否则第一轮会偏高
    for text in texts[:5]:
        module.scan(text)

    started = time.perf_counter()
    for _ in range(args.rounds):
        for text in texts:
            module.scan(text)
    elapsed = time.perf_counter() - started

    per_ms = elapsed / (args.rounds * len(texts)) * 1000
    print(f"单条文本全量规则扫描: 平均 {per_ms:.3f} ms"
          f"（{args.rounds} 轮 × {len(texts)} 条，总 {elapsed:.2f}s）")
    print(f"相对于一次模型调用（约 {MODEL_CALL_MS:.0f} ms）的占比: {per_ms / MODEL_CALL_MS * 100:.2f}%")
    print()
    print("注意：这个数只说明「匹配」这一步不贵，不等于「防御零成本」。")
    print("      真要说成本，还得算规则维护、规则冲突和误伤。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
