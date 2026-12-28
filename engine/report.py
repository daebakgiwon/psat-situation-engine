#!/usr/bin/env python3
"""회차 산출물 — 문제지ㆍ정답표ㆍ해설ㆍ엑셀ㆍ리포트.

python3 engine/report.py 5S1 [--dir draft] [--stage "1차 마감"|"2차 마감"|"최종"]
  → runs/5S1/out/문제지.txt, 정답표.md, 해설.md, 유형표.csv, <시험>.xlsx(시트 문항ㆍ자리표ㆍ유형), 리포트.md
  --stage 를 주면 제출용 이름 사본도 만든다: out/제출/27심화_상판_전국_01회_문제지_YYMMDD_HHMM_<단계>.txt ㆍ 해설지 .md

문항 유형(해설지 기입, 2026-12-21 공지): 문항마다 다섯 유형 가운데 하나 — engine/types_.py.
회차 표기(2026-11-30 공지): 문제지 상단ㆍ빠른정답표ㆍ총평 왼쪽 위는 시행 회차 — engine/naming.py.
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load_item, load_json, render_item, run_dir, 글자수  # noqa: E402
import naming  # noqa: E402
from types_ import 유형 as 유형of, 유형들  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--dir", default="draft")
    ap.add_argument("--stage", choices=naming.단계들, help="제출용 이름 사본의 진행단계")
    a = ap.parse_args()
    run = run_dir(a.run)
    plan = load_json(run / "plan.json")
    out = run / "out"
    out.mkdir(exist_ok=True)
    items = {s["번호"]: load_item(run, s["번호"], a.dir) for s in plan["자리"]}
    have = {n: x for n, x in items.items() if x}
    head = naming.회차표기(plan)      # 시행 회차(없으면 시험 이름)
    types = {s["번호"]: 유형of(s, have.get(s["번호"])) for s in plan["자리"]}
    paper = [f"{head} — 상황판단 ({plan['트랙']}, {plan['문항수']}문항)", ""]
    sol = [f"# {head} 상황판단 해설", "", f"## 총평 — {head}", ""]
    if (run / "총평.md").exists():     # v0.6: 총평(engine/지시/총평.md, tools/summary_check.py)
        sol += [p.strip() for p in (run / "총평.md").read_text(encoding="utf-8").strip().split("\n") if p.strip()]
        sol = sum(([p, ""] if p and not p.startswith("#") else [p] for p in sol), [])
    sol += ["| 유형 | 문항 | 수 |", "|---|---|---|"]
    for t in 유형들:
        ns = [str(n) for n, v in types.items() if v == t]
        sol.append(f"| {t} | {', '.join(ns) or '-'} | {len(ns)} |")
    sol.append("")
    rows = []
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
        sol += [f"## {n}번 정답 {x['정답']} · 유형: {types[n]} ({s['배점']}점)", ""]
        if x.get("논평"):                # v0.6: 논평(engine/지시/논평.md)
            sol += [f"**논평** {x['논평']}", ""]
        # 퀴즈ㆍ계산ㆍ선정은 풀이(표ㆍ경우)를 먼저, 판정은 뒤에 짧게(조교 피드백 T1, 2026-12-06)
        solve_first = s["갈래"] in ("퀴즈", "규칙", "셈", "선정", "세뒤")
        ver = [f"- {p.get('판정')} {p.get('설명')} ({p.get('근거위치')})" for p in h.get("정오판단") or []]
        walk = ([h["표"], ""] if h.get("표") else []) + [f"  {st_}" for st_ in h.get("풀이") or []]
        sol += (walk + ver) if solve_first else (ver + walk)
        if h.get("빠른길"):
            sol.append(f"- 빠른 길: {h['빠른길']}")
        sol.append("")
        rows.append({"번호": n, "유형": types[n], "갈래": s["갈래"], "배점": s["배점"], "등급": s["등급"], "닻": s["닻"], "소재": x.get("소재"),
                     "분야": x.get("분야"), "발문": x["발문"], "세트 지문": x.get("세트지문") or "", "지문": x.get("지문") or "",
                     "보기": x.get("보기") or "", "선지": x["선지"], "정답": x["정답"], "지문 글자수": 글자수(x.get("지문")),
                     "해설": json.dumps(x.get("해설"), ensure_ascii=False), "출처": json.dumps(x.get("출처"), ensure_ascii=False)})
    (out / "문제지.txt").write_text("\n".join(paper), encoding="utf-8")
    (out / "해설.md").write_text("\n".join(sol), encoding="utf-8")
    key = [f"**빠른 정답표 — {head}**", "", "| 번호 | " + " | ".join(str(s["번호"]) for s in plan["자리"]) + " |", "|---" * (len(plan["자리"]) + 1) + "|",
           "| 정답 | " + " | ".join((have.get(s["번호"]) or {}).get("정답", "") for s in plan["자리"]) + " |",
           "| 배점 | " + " | ".join(str(s["배점"]) for s in plan["자리"]) + " |",
           "| 유형 | " + " | ".join(types[s["번호"]] for s in plan["자리"]) + " |"]
    (out / "정답표.md").write_text("\n".join(key) + "\n", encoding="utf-8")
    csv = ["번호,정답,배점,유형"] + [f"{s['번호']},{(have.get(s['번호']) or {}).get('정답', '')},{s['배점']},{types[s['번호']]}" for s in plan["자리"]]
    (out / "유형표.csv").write_text("\n".join(csv) + "\n", encoding="utf-8-sig")      # 성적 입력용(엑셀에서 바로 열림)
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
        cols = ["번호", "구분", "갈래", "유형", "닻", "응답 형식", "배점", "등급", "정답", "요약"]
        ws2.append(cols)
        for s in plan["자리"]:
            ws2.append([types[s["번호"]] if c == "유형" else s.get(c) for c in cols])
        ws3 = wb.create_sheet("유형")
        ws3.append(["번호", "정답", "배점", "유형"])
        for s in plan["자리"]:
            ws3.append([s["번호"], (have.get(s["번호"]) or {}).get("정답", ""), s["배점"], types[s["번호"]]])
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
           f"- 유형 {dict(Counter(types.values()))}",
           f"- 시행 회차 {head}" + (f" (구 명칭 {plan['시행회차']['구명칭']} — 파일ㆍ표기에는 쓰지 않음)" if (plan.get('시행회차') or {}).get('구명칭') else ""),
           f"- 배점 합 {sum(s['배점'] for s in plan['자리'])}"]
    if last:
        ds = [r["난도"] for r in last if r.get("난도") is not None]
        rep.append(f"- 마지막 블라인드({blind[-1].stem}): 고칠 문항 {sum(1 for r in last if r['고칠것'])}/{len(last)}, 체감 난도 평균 {sum(ds) / len(ds):.2f}" if ds else "")
    bad_t = [f"{n}번 '{v}'" for n, v in types.items() if v not in 유형들]
    if bad_t:
        rep.append(f"- **유형 이름이 다섯 가지 밖**: {', '.join(bad_t)}")
    for where, msg in naming.표기점검(plan, {"문제지": paper[0], "해설": "\n".join(sol[:4]), "정답표": key[0]}):
        rep.append(f"- **회차 표기** {where}: {msg}")
    if a.stage:
        sub = out / "제출"
        sub.mkdir(exist_ok=True)
        for 분류, src in (("문제지", "문제지.txt"), ("해설지", "해설.md")):
            dst = sub / (naming.파일이름(plan, 분류, a.stage) + Path(src).suffix)
            dst.write_text((out / src).read_text(encoding="utf-8"), encoding="utf-8")
            rep.append(f"- 제출 이름: {dst.name}")
    (out / "리포트.md").write_text("\n".join(rep) + "\n", encoding="utf-8")
    print(f"{out} — 문제지ㆍ해설ㆍ정답표ㆍ엑셀ㆍ리포트 (문항 {len(have)}/{plan['문항수']})")


if __name__ == "__main__":
    main()
