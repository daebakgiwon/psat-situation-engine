#!/usr/bin/env python3
"""기출에 먼저 돌려 보기 — 사전 검사의 규칙이 기출을 얼마나 거는지 잰다(언어논리 엔진의 '기준은 기출이다').

python3 tools/calibrate.py [--years 2022-2026] [--track 5급]
규칙을 더하거나 고치기 전에 돌리고, 기출이 자주 걸리는 규칙은 넣지 않는다.
"""
import argparse
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))
sys.path.insert(0, str(ROOT / "tools"))
from common import config, gichul, options_list  # noqa: E402
import preflight as P  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--years", default="2022-2026")
    ap.add_argument("--track", default="")
    a = ap.parse_args()
    y0, y1 = map(int, a.years.split("-"))
    cfg = config("5급")
    hits, n, ex = Counter(), 0, {}
    for x in gichul().values():
        if not (y0 <= x["학년도"] <= y1) or (a.track and x["엔진 구분"] != a.track):
            continue
        n += 1
        out = []
        if x.get("법조문"):
            P.check_law(x, out)
        P.check_style(x, cfg, out)
        ops = options_list(x["선지"] or "")
        if (x["응답 형식"] or "").startswith("수치"):
            ns = [P.nums_in(o)[0] if P.nums_in(o) else None for o in ops]
            if None not in ns and ns != sorted(ns):
                out.append("② 수치 선지 오름차순 아님")
        if (x["응답 형식"] or "").startswith("합답"):
            cs = [P.parse_combo(o) for o in ops]
            if all(cs) and cs != sorted(cs, key=P.combo_key):
                out.append("② 합답 선지 차례")
        for l in out:
            k = re.sub(r"\d+번째", "N번째", l.split(" — ")[0])
            hits[k] += 1
            ex.setdefault(k, x["문항 ID"])
    print(f"기출 {n}문항({a.years} {a.track or '전체'})")
    for k, v in hits.most_common():
        print(f"  {v:4d} ({v / n:5.1%})  {k}   예: {ex[k]}")
    if not hits:
        print("  걸린 곳 없음")


if __name__ == "__main__":
    main()
