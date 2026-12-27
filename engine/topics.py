#!/usr/bin/env python3
"""소재 검사 — runs/<회차>/소재.json 을 기출ㆍ회차 안ㆍ회의록 규칙에 대 본다.

python3 engine/topics.py 5S1
  [빠짐] 소재가 없는 자리   [금지] 각도ㆍ회전ㆍ방위 낱말   [과학 많음] 회차 상한 넘음
  [법령 없음] 법조문 자리에 법령ㆍ조가 없음   [법령 겹침] 같은 법령 두 번
  [기출 소재?] 핵심낱말 둘 넘게가 한 기출 문항에 함께 나옴. 7급ㆍ민경채 기출은 기본 회차처럼 가벼운 겹침 허용 —
               핵심낱말이 모두 겹칠 때만 [기출 소재·7급?]로 보인다(사용자 2026-12-21 '7급 기출도 기본이랑 같은 취급')   [회차 겹침] 두 자리의 핵심낱말이 둘 넘게 같음
  [틀 많음] 같은 틀이 넷 이상(v0.2)   [이전 회차] 다른 회차(runs/*/소재.json)와 소재ㆍ법령이 겹침(v0.2)
  [제출 회차] 이미 제출한 회차(engine/data/제출회차)와 같은 조문, [제출 회차?] 소재 낱말이 비슷함(사용자 2026-12-07)
  [언어논리 기출?]ㆍ[언어논리 제출?] 글 자리(텍스트ㆍ세트ㆍ법글)가 언어논리 기출ㆍ제출 회차와 소재가 비슷함(v0.5, engine/verbal.py)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import config, gichul, load_json, run_dir  # noqa: E402
import submitted  # noqa: E402
import verbal  # noqa: E402


def main():
    name = sys.argv[1]
    run = run_dir(name)
    plan = load_json(run / "plan.json")
    cfg = config(plan["트랙"])
    T = load_json(run / "소재.json")
    G = [x for x in gichul().values() if x["학년도"] >= 2016]
    texts = {x["문항 ID"]: (x.get("지문") or "") + (x.get("세트 지문") or "") for x in G}
    prev = {}
    for p in sorted(run.parent.glob("*/소재.json")):
        if p.parent.name == name or p.parent.name.startswith("T"):
            continue
        for k, v in load_json(p).items():
            prev[(p.parent.name, k)] = v
    frames = {}
    bad = 0
    sci = []
    laws = {}
    kws = {}
    for s in plan["자리"]:
        n = s["번호"]
        t = T.get(str(n))
        if not t:
            print(f"{n:02d} [빠짐]")
            bad += 1
            continue
        notes = []
        blob = " ".join(str(v) for v in t.values())
        for w in cfg["소재"]["금지낱말"]:
            if w in blob:
                notes.append(f"[금지] '{w}'")
        if t.get("분야") == "과학":
            sci.append(n)
        if s["갈래"] in ("법조", "법적"):
            lw = t.get("법령") or ""
            if not lw:
                notes.append("[법령 없음]")
            else:
                m = re.match(r"\s*([^\s,(]+(?:법|령|규칙))", lw)
                key = m.group(1) if m else lw[:12]
                laws.setdefault(key, []).append(n)
        kw = [k for k in (t.get("핵심낱말") or []) if len(k) >= 2]
        kws[n] = set(kw)
        if len(kw) >= 2:
            hit = [(gid, sum(k in tx for k in kw)) for gid, tx in texts.items()]
            gtrack = {x["문항 ID"]: x["엔진 구분"] for x in G}
            hit5 = [h for h in hit if gtrack[h[0]] == "5급" and h[1] >= max(2, len(kw) - 1)]
            hit7 = [h for h in hit if gtrack[h[0]] != "5급" and h[1] >= len(kw)]      # 가벼운 겹침 허용
            if hit5:
                notes.append("[기출 소재?] " + ", ".join(f"{g}({c})" for g, c in sorted(hit5, key=lambda h: -h[1])[:3]))
            if hit7:
                notes.append("[기출 소재·7급?] " + ", ".join(f"{g}({c})" for g, c in sorted(hit7, key=lambda h: -h[1])[:3]))
        frames.setdefault(t.get("틀") or "?", []).append(n)
        for (r, k), v in prev.items():
            pk = {w for w in (v.get("핵심낱말") or []) if len(w) >= 2}
            same_law = t.get("법령") and v.get("법령") and t["법령"].split()[0] == v["법령"].split()[0]
            if len(set(kw) & pk) >= 2 or same_law or t.get("소재") == v.get("소재"):
                notes.append(f"[이전 회차] {r}-{k} {v.get('소재', '')[:20]}")
        for lvl, msg in submitted.check(t):
            notes.append(f"[제출 회차{'' if lvl == '[고침]' else '?'}] {msg}")
        notes += verbal.check(t, s["갈래"])
        hard = [x for x in notes if not x.startswith(("[기출 소재", "[제출 회차?]", "[언어논리"))]
        bad += len(hard)
        print(f"{n:02d} {s['갈래']:3} {t.get('분야', '?'):3} {t.get('소재', '')[:40]}" + ("  " + " ".join(notes) if notes else ""))
    if len(sci) > cfg["소재"]["과학_상한"]:
        print(f"[과학 많음] {sci} — 상한 {cfg['소재']['과학_상한']} [회의록]")
        bad += 1
    for k, ns in frames.items():
        if k == "?":
            print(f"[틀 없음] {ns} — 소재마다 '틀'을 적는다(집필기준 2-1의 6)")
            bad += 1
        elif len(ns) > 3:
            print(f"[틀 많음] '{k}' {ns} — 상한 3")
            bad += 1
    for k, ns in laws.items():
        if len(ns) > 1:
            print(f"[법령 겹침] {k}: {ns}")
            bad += 1
    ns = sorted(kws)
    for i, a in enumerate(ns):
        for b in ns[i + 1:]:
            c = kws[a] & kws[b]
            if len(c) >= 2:
                print(f"[회차 겹침] {a}ㆍ{b}: {sorted(c)}")
                bad += 1
    print(f"— 걸린 자리 {bad}" + ("" if bad else f" → python3 engine/confirm.py {name}"))


if __name__ == "__main__":
    main()
