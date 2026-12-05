#!/usr/bin/env python3
"""소재 검사 — runs/<회차>/소재.json 을 기출ㆍ회차 안ㆍ회의록 규칙에 대 본다.

python3 engine/topics.py 5S1
  [빠짐] 소재가 없는 자리   [금지] 각도ㆍ회전ㆍ방위 낱말   [과학 많음] 회차 상한 넘음
  [법령 없음] 법조문 자리에 법령ㆍ조가 없음   [법령 겹침] 같은 법령 두 번
  [기출 소재?] 핵심낱말 둘 넘게가 한 기출 문항에 함께 나옴   [회차 겹침] 두 자리의 핵심낱말이 둘 넘게 같음
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import config, gichul, load_json, run_dir  # noqa: E402


def main():
    name = sys.argv[1]
    run = run_dir(name)
    plan = load_json(run / "plan.json")
    cfg = config(plan["트랙"])
    T = load_json(run / "소재.json")
    G = [x for x in gichul().values() if x["학년도"] >= 2016]
    texts = {x["문항 ID"]: (x.get("지문") or "") + (x.get("세트 지문") or "") for x in G}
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
            hit = [h for h in hit if h[1] >= max(2, len(kw) - 1)]
            if hit:
                notes.append("[기출 소재?] " + ", ".join(f"{g}({c})" for g, c in sorted(hit, key=lambda h: -h[1])[:3]))
        hard = [x for x in notes if not x.startswith("[기출 소재?]")]
        bad += len(hard)
        print(f"{n:02d} {s['갈래']:3} {t.get('분야', '?'):3} {t.get('소재', '')[:40]}" + ("  " + " ".join(notes) if notes else ""))
    if len(sci) > cfg["소재"]["과학_상한"]:
        print(f"[과학 많음] {sci} — 상한 {cfg['소재']['과학_상한']} [회의록]")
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
