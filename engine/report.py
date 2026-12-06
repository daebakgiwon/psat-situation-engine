#!/usr/bin/env python3
"""회차 산출물 — 문제지ㆍ정답표ㆍ해설ㆍ엑셀ㆍ리포트.

python3 engine/report.py 5S1 [--dir draft]
  → runs/5S1/out/문제지.txt, 정답표.md, 해설.md, <시험>.xlsx(시트 문항ㆍ자리표, 기출통합데이터와 같은 칸 이름), 리포트.md
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load_item, load_json, render_item, run_dir, 글자수  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--dir", default="draft")
    a = ap.parse_args()
    run = run_dir(a.run)
    plan = load_json(run / "plan.json")
    out = run / "out"
    out.mkdir(exist_ok=True)
    items = {s["번호"]: load_item(run, s["번호"], a.dir) for s in plan["자리"]}
    have = {n: x for n, x in items.items() if x}
    paper, sol, rows = [f"{plan['시험']} — 상황판단 ({plan['트랙']}, {plan['문항수']}문항)", ""], [f"# {plan['시험']} 해설", ""], []
    for s in plan["자리"]:
        n = s["번호"]
        x = have.get(n)
        if not x:
            paper += [f"{n}. (아직 없음)", ""]
            continue
        st = None
        if x.get("세트지문"):
            st = f"※ 다음 글을 읽고 물음에 답하시오. [문 {s['세트'][0]} ～ 문 {s['세트'][1]}]\n\n{x['세트지문']}"
        paper += [render_item(x, num=n, set_text=st), ""]
        h = x.get("해설") or {}
        sol += [f"## {n}번 ({s['갈래']}, {s['배점']}점) 정답 {x['정답']}", ""]
        # 퀴즈ㆍ계산ㆍ선정은 풀이(표ㆍ경우)를 먼저, 판정은 뒤에 짧게(조교 피드백 T1, 2026-12-06)
        solve_first = s["갈래"] in ("퀴즈", "규칙", "셈", "선정", "세뒤")
        ver = [f"- {p.get('판정')} {p.get('설명')} ({p.get('근거위치')})" for p in h.get("정오판단") or []]
        walk = ([h["표"], ""] if h.get("표") else []) + [f"  {st_}" for st_ in h.get("풀이") or []]
        sol += (walk + ver) if solve_first else (ver + walk)
        if h.get("빠른길"):
            sol.append(f"- 빠른 길: {h['빠른길']}")
        sol.append("")
        rows.append({"번호": n, "갈래": s["갈래"], "배점": s["배점"], "등급": s["등급"], "닻": s["닻"], "소재": x.get("소재"),
                     "분야": x.get("분야"), "발문": x["발문"], "세트 지문": x.get("세트지문") or "", "지문": x.get("지문") or "",
                     "보기": x.get("보기") or "", "선지": x["선지"], "정답": x["정답"], "지문 글자수": 글자수(x.get("지문")),
                     "해설": json.dumps(x.get("해설"), ensure_ascii=False), "출처": json.dumps(x.get("출처"), ensure_ascii=False)})
    (out / "문제지.txt").write_text("\n".join(paper), encoding="utf-8")
    (out / "해설.md").write_text("\n".join(sol), encoding="utf-8")
    key = ["| 번호 | " + " | ".join(str(s["번호"]) for s in plan["자리"]) + " |", "|---" * (len(plan["자리"]) + 1) + "|",
           "| 정답 | " + " | ".join((have.get(s["번호"]) or {}).get("정답", "") for s in plan["자리"]) + " |",
           "| 배점 | " + " | ".join(str(s["배점"]) for s in plan["자리"]) + " |"]
    (out / "정답표.md").write_text("\n".join(key) + "\n", encoding="utf-8")
    try:
        import openpyxl
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "문항"
        if rows:
            ws.append(list(rows[0]))
            for r in rows:
                ws.append(list(r.values()))
        ws2 = wb.create_sheet("자리표")
        cols = ["번호", "구분", "갈래", "닻", "응답 형식", "배점", "등급", "정답", "요약"]
        ws2.append(cols)
        for s in plan["자리"]:
            ws2.append([s[c] for c in cols])
        wb.save(out / f"{plan['시험']}.xlsx")
    except ImportError:
        print("(openpyxl 이 없어 엑셀은 건너뜀)")
    blind = [p for p in sorted((run / "점검").glob("*.json"))
             if isinstance(load_json(p), list) and all(isinstance(r, dict) for r in load_json(p))]   # fixes.json 같은 것은 뺀다
    last = load_json(blind[-1]) if blind else []
    rep = [f"# {plan['시험']} 리포트", "",
           f"- 문항 {len(have)}/{plan['문항수']}, 갈래 {dict(Counter(s['갈래'] for s in plan['자리']))}",
           f"- 정답 분포 {dict(sorted(Counter(x['정답'] for x in have.values()).items()))}",
           f"- 분야 {dict(Counter(x.get('분야') for x in have.values()))}",
           f"- 배점 합 {sum(s['배점'] for s in plan['자리'])}"]
    if last:
        ds = [r["난도"] for r in last if r.get("난도") is not None]
        rep.append(f"- 마지막 블라인드({blind[-1].stem}): 고칠 문항 {sum(1 for r in last if r['고칠것'])}/{len(last)}, 체감 난도 평균 {sum(ds) / len(ds):.2f}" if ds else "")
    (out / "리포트.md").write_text("\n".join(rep) + "\n", encoding="utf-8")
    print(f"{out} — 문제지ㆍ해설ㆍ정답표ㆍ엑셀ㆍ리포트 (문항 {len(have)}/{plan['문항수']})")


if __name__ == "__main__":
    main()
