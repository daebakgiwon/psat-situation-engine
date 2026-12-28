#!/usr/bin/env python3
"""설계안 컨펌 — 번호별 갈래ㆍ닻ㆍ소재ㆍ글 구조를 사용자에게 보이고, 컨펌을 받은 뒤에만 집필로 간다.

python3 engine/confirm.py 5S1                       → runs/5S1/설계안_컨펌.md (사용자에게 보이고 멈춘다)
python3 engine/confirm.py 5S1 --ok "사용자의 말"     → runs/5S1/컨펌.json → python3 engine/packet.py 5S1
사용자가 그 회차의 컨펌을 생략하라고 하면 --ok "컨펌 생략: 사용자의 말".
"""
import argparse
import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load_json, run_dir, save_json  # noqa: E402
import naming  # noqa: E402
from types_ import 제안 as 유형제안  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--ok", default="")
    a = ap.parse_args()
    run = run_dir(a.run)
    plan = load_json(run / "plan.json")
    T = load_json(run / "소재.json")
    if a.ok:
        save_json(run / "컨펌.json", {"말": a.ok, "때": datetime.datetime.now().isoformat(timespec="minutes")})
        print(f"컨펌 기록 → python3 engine/packet.py {a.run}")
        return
    L = [f"# {naming.회차표기(plan)} 설계안 ({plan['트랙']} {plan['문항수']}문항)", "",
         "| 번호 | 갈래 | 유형 | 배점 | 닻 | 발문 | 분야 | 소재 | 글 구조 |", "|---|---|---|---|---|---|---|---|---|"]
    for s in plan["자리"]:
        t = T.get(str(s["번호"]), {})
        st = s["발문"].replace("다음 글을 근거로 판단할 때", "…").replace("다음 글과 <상황>을 근거로 판단할 때", "…<상황>…")
        L.append(f"| {s['번호']} | {s['갈래']} | {t.get('유형') or 유형제안(s['갈래'])} | {s['배점']} | {s['닻']} | {st[:40]} | {t.get('분야', '')} | {t.get('소재', '')} | {t.get('글구조', '')} |")
    (run / "설계안_컨펌.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{run}/설계안_컨펌.md — 사용자에게 보이고 컨펌을 받는다(받기 전에는 집필로 가지 않는다)")


if __name__ == "__main__":
    main()
