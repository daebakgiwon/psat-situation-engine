#!/usr/bin/env python3
"""검수 페이지(상황판단) — 언어논리 엔진의 검수 페이지 틀(review_template.html)을 그대로 쓰고 데이터만 상황판단 회차로 채운다.

python3 tools/pages/build_review.py <회차> ["고친 곳 JSON"]
결과: runs/<회차>/out/검수페이지.html → Artifact로 게시하고 db 를 선언한다(의견: 컬렉션 reviews, 문서 qNN).
"""
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "engine"))
from common import config, gichul, load_json, run_dir, 글자수  # noqa: E402

name = sys.argv[1]
run = run_dir(name)
plan = load_json(run / "plan.json")
slots = {s["번호"]: s for s in plan["자리"]}
fixes = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")) if len(sys.argv) > 2 else {}

blind = {}
for p in sorted((run / "점검").glob("[bB]*.json")):
    for r in load_json(p):
        blind[r["번호"]] = r          # 나중 묶음(다시 풀기)이 앞 것을 덮는다

pf = subprocess.run([sys.executable, str(ROOT / "tools/preflight.py"), name], capture_output=True, text=True).stdout
notes, cur = {}, None
for line in pf.splitlines():
    m = re.match(r"^(\d\d) ", line)
    if m:
        cur = int(m.group(1))
        continue
    if cur and "[참고]" in line:
        notes.setdefault(cur, []).append(re.sub(r"^\s*\S+\s*\[참고\]\s*", "", line).split(" — ")[0][:60])

G = gichul()
ref = Counter(x["갈래"] for x in G.values() if x["엔진 구분"] == plan["트랙"] and 2022 <= x["학년도"] <= 2026)
items = []
for n in range(1, plan["문항수"] + 1):
    x = load_json(run / "draft" / f"{n:02d}.json")
    s = slots[n]
    st = s.get("세트")
    passage = x.get("지문") or ""
    if st and n == st[0] and x.get("세트지문"):
        passage = x["세트지문"] + ("\n" + passage if passage.strip() else "")
    h = x.get("해설") or {}
    b = blind.get(n, {})
    ans = b.get("답") or []
    L = 글자수(passage)
    lo, hi = s["길이"]["목표"]
    if st and n == st[0] and s["길이"].get("세트지문_목표"):
        lo, hi = s["길이"]["세트지문_목표"]
    facts = []
    for src in x.get("출처") or []:
        for q in src.get("인용") or []:
            facts.append({"v": "부합", "item": q, "basis": "", "src": src.get("자료", "")})
        if not src.get("인용"):
            facts.append({"v": "", "item": src.get("자료", ""), "basis": "", "src": src.get("url", "")})
    walk = (["논평: " + x["논평"]] if x.get("논평") else []) + ([h["표"]] if h.get("표") else []) + list(h.get("풀이") or [])
    if h.get("빠른길"):
        walk.append("빠른 길: " + h["빠른길"])
    st_info = None
    if st:
        st_info = {"range": f"{st[0]}～{st[-1]}", "way": "같음", "ownFrom": 0}
    aid = s["닻"]
    m = re.match(r"(\d{4})-([A-Z0-9]+)-(\d+)", aid)
    exam = {"SJ5": "5급", "SJW": "외교관", "SJ7": "7급", "SJ7A": "7급 추가채용", "SJ7P": "7급 모의", "SJ7X": "7급 예시", "SJM": "민경채"}
    anchor = f"{m.group(1)}년 {exam.get(m.group(2), m.group(2))} {int(m.group(3))}번" if m else aid
    items.append({
        "n": n, "anchor": anchor, "stage": "최종본", "type": s["갈래"], "kind": s["갈래"], "topic": x.get("소재", ""), "area": x.get("분야", ""),
        "level": s["등급"], "pts": s["배점"], "stem": x["발문"], "passage": passage, "box": x.get("보기") or "", "opts": x["선지"],
        "key": x["정답"],
        "verdicts": [{"v": j.get("판정"), "d": j.get("설명", ""), "loc": j.get("근거위치", "")} for j in h.get("정오판단") or []],
        "form": "", "subArea": x.get("틀", ""), "hType": s["응답 형식"],
        "noteTitle": "풀이", "notes": walk, "plainNotes": True,
        "solveFirst": s["갈래"] in ("퀴즈", "규칙", "셈", "선정", "세뒤"),
        "diffP": [["=", passage]], "diffO": [["=", "\n".join(t for t in (x.get("보기") or "", x["선지"]) if t.strip())]],
        "changes": ([c] if isinstance((c := fixes.get(str(n), [])), str) else c), "facts": facts,
        "blind": {"ok": bool(ans) and all(a == x["정답"] for a in ans), "ans": ", ".join(map(str, ans)),
                  "conf": min(b.get("확신") or [0]) if b.get("확신") else None},
        "len": L, "ratio": 1, "range": [lo, hi] if hi else None, "rangeKey": s["갈래"], "set": st_info,
        "flags": notes.get(n, []) + [f"체감 {b['난도']:.1f} / 닻 {b['닻난도']:.1f} / 목표 {s['체감목표'][0]}～{s['체감목표'][1]}"] if b.get("난도") is not None else notes.get(n, []),
        "boost": None, "audited": bool(fixes.get(str(n))),
    })
meta = {"exam": plan["시험"], "refYears": "2022~2026", "refPerYear": {k: round(v / 5, 1) for k, v in ref.items()},
        "kinds": dict(Counter(q["kind"] for q in items))}
js = json.dumps({"items": items, "meta": meta}, ensure_ascii=False).replace("<", "\\u003c")
t = (Path(__file__).parent / "review_template.html").read_text(encoding="utf-8")
t = (t.replace("원문 대비", "고친 곳").replace("원문에서", "엔진 초안에서").replace(" · 원문의 ", " · 기출의 ").replace("수정본", "최종본")
     .replace("언어논리", "상황판단"))
store = re.sub(r"[^0-9A-Za-z가-힣]", "", plan["시험"]) + "-review"
out = run / "out" / "검수페이지.html"
out.write_text(t.replace("__DATA__", js).replace("__TITLE__", f"{plan['시험']} 검수")
               .replace("__SUB__", f"PSAT 상황판단 · {plan['문항수']}문항").replace("__STORE__", store), encoding="utf-8")
print(out, len(js) // 1024, "KB")
