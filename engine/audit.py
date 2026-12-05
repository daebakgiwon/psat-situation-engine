#!/usr/bin/env python3
"""블라인드 점검 — 우리 문항과 그 자리 닻(기출)을 섞어 정답 없이 풀린다. 난도는 닻과 나란히 잰다.

python3 engine/audit.py make 5S1 b1 1 2 3 4 5 [--dir draft]
    → runs/5S1/audit/b1/q/*.txt(우리 + 닻 섞음, 이름으로 가릴 수 없음), key.json, 지시_{A,B,C}{1,2}.md
    몫마다 에이전트 하나, 몫마다 답 폴더 ans_<몫>/ 따로(v0.3). AㆍB는 강한 풀이자(시간ㆍ난도ㆍ애매),
    C는 약한 모델(Haiku)로 도구 없이 수험생처럼 푼다 — 강한 풀이자는 기출도 다 맞혀 정답률을 못 재므로,
    C의 정답률을 닻과 견주어 정답률 대용으로 쓴다.
python3 engine/audit.py sum 5S1 b1
    → runs/5S1/점검/b1.md ㆍ b1.json: 정답 일치, 확신, 애매, 체감 난도(우리/닻/목표), 풀이 시간, 고칠 것
"""
import argparse
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ENG, config, gichul, load_item, load_json, render_item, run_dir, save_json, set_text_of  # noqa: E402


def our_text(x, n):
    st = None
    if x.get("세트지문"):
        st = f"※ 다음 글을 읽고 물음에 답하시오.\n\n{x['세트지문']}"
    return render_item(x, num=n, set_text=st)


def make(name, tag, nums, src):
    run = run_dir(name)
    plan = {s["번호"]: s for s in load_json(run / "plan.json")["자리"]}
    G = gichul()
    pack = run / "audit" / tag
    (pack / "q").mkdir(parents=True, exist_ok=True)
    rng = random.Random(f"{name}-{tag}")
    units = []
    for n in nums:
        x = load_item(run, n, src)
        if not x:
            raise SystemExit(f"{n}번 문항 없음({src})")
        if n in [s[1] for s in load_json(run / "plan.json")["세트"]] and not x.get("세트지문"):
            front = load_item(run, plan[n]["세트"][0], src) or {}
            x = dict(x, 세트지문=front.get("세트지문"))
        units.append(("우리", n, our_text(x, n), x["정답"]))
        a = G[plan[n]["닻"]]
        if a["문항 ID"] not in [u[1] for u in units]:
            units.append(("닻", a["문항 ID"], render_item(a, num=n, set_text=set_text_of(a, single=True)), a["정답"]))
    rng.shuffle(units)
    key = {}
    for i, (kind, who, text, ans) in enumerate(units, 1):
        fn = f"Q{i:02d}"
        first, rest = text.split(". ", 1) if text[0].isdigit() else ("", text)
        if first.isdigit():
            text = f"[{fn}] " + rest      # 번호를 지운다 — 같은 번호 둘이 짝을 드러내지 않게
        else:      # 세트 지문이 앞에 있으면 문항 줄의 번호만 바꾼다
            text = re.sub(r"(?m)^\d+\. ", f"[{fn}] ", text, count=1)
        (pack / "q" / f"{fn}.txt").write_text(text, encoding="utf-8")
        key[fn] = {"종류": kind, "번호": who, "정답": ans}
    (run / "점검" / "keys").mkdir(parents=True, exist_ok=True)
    save_json(run / "점검" / "keys" / f"{tag}.json", key)     # 풀이자가 볼 수 없게 묶음 밖에 둔다(v0.3)
    base = (ENG / "지시/초안점검.md").read_text(encoding="utf-8")
    qs = sorted(key)
    half = (len(qs) + 1) // 2
    parts = [(1, qs[:half]), (2, qs[half:])]
    weak = ("\n\n## 풀이자 C — 수험생 흉내(v0.3)\n"
            "너는 시험장의 수험생이다. 코드ㆍ스크립트ㆍ계산기 도구를 쓰지 않고 머리와 손 계산으로만 푼다. "
            "문항마다 실제 시험처럼 2분 남짓 안에 답을 정하고, 오래 붙잡지 않는다. 확신이 없어도 답은 하나 고른다. "
            "`풀이초`는 네가 실제로 쓴 생각의 양을 시험 시간으로 어림한 값이다.\n")
    for who in "ABC":
        for k, qq in parts:
            d = pack / f"ans_{who}{k}"
            d.mkdir(exist_ok=True)
            t = base.replace("{PACK}", str(pack)).replace("{ANS}", f"ans_{who}{k}")
            if who == "C":
                t += weak
            t += (f"\n\n너는 풀이자 {who}{k}다. 네 몫은 {qq[0]}~{qq[-1]}({len(qq)}문항)이고 다른 문항은 열지 않는다. "
                  f"답은 `{d}/`에만 저장하고(이 폴더에는 너만 쓴다) 다른 ans_ 폴더와 key.json 은 열지 않는다. "
                  "파일 이름은 문항 파일과 같게(Q01.json …).\n")
            (pack / f"지시_{who}{k}.md").write_text(t, encoding="utf-8")
    print(f"{pack} — 문항 {len(units)}(우리 {len(nums)}) → 풀이자 6몫: 지시_A1ㆍA2ㆍB1ㆍB2(강한 풀이자 둘), 지시_C1ㆍC2(약한 모델, 수험생 흉내)")


def num(v, d=None):
    try:
        return float(v)
    except (TypeError, ValueError):
        return d


def summarize(name, tag):
    run = run_dir(name)
    plan_all = load_json(run / "plan.json")
    cfg = config(plan_all["트랙"])
    plan = {s["번호"]: s for s in plan_all["자리"]}
    pack = run / "audit" / tag
    kp = run / "점검" / "keys" / f"{tag}.json"
    key = load_json(kp if kp.exists() else pack / "key.json")
    ans = {w: {} for w in "ABC"}
    for w in "ABC":
        for p in sorted(pack.glob(f"ans_{w}*/Q*.json")):
            try:
                ans[w][p.stem] = load_json(p)
            except json.JSONDecodeError:
                print(f"  ({w} {p.name} 읽지 못함)")
    anchor_d, anchor_t = {}, {}
    for fn, k in key.items():
        if k["종류"] == "닻":
            ds = [num(ans[w].get(fn, {}).get("난도")) for w in "AB"]
            ds = [d for d in ds if d is not None]
            anchor_d[k["번호"]] = sum(ds) / len(ds) if ds else None
            ts = [num(ans[w].get(fn, {}).get("풀이초")) for w in "AB"]
            ts = [t for t in ts if t is not None]
            anchor_t[k["번호"]] = sum(ts) / len(ts) if ts else None
    rows, out, rows_c = [], [], []
    for fn, k in sorted(key.items(), key=lambda kv: (isinstance(kv[1]["번호"], str), str(kv[1]["번호"]).zfill(3))):
        if k["종류"] != "우리":
            continue
        n = k["번호"]
        s = plan[n]
        js = [ans[w].get(fn) for w in "AB" if ans[w].get(fn)]
        right = [j.get("답") == k["정답"] for j in js]
        conf = [num(j.get("확신"), 0) for j in js]
        diff = [num(j.get("난도")) for j in js if num(j.get("난도")) is not None]
        secs = [num(j.get("풀이초")) for j in js if num(j.get("풀이초")) is not None]
        d = sum(diff) / len(diff) if diff else None
        ad = anchor_d.get(s["닻"])
        fix = []
        if js and not all(right):
            fix.append("[정답 불일치] " + " / ".join(f"{j.get('답')}" for j in js))
        if any(c <= 3 for c in conf) or any(j.get("애매영향") == "있음" for j in js):
            fix.append("[애매: 고침] " + " | ".join(j.get("애매", "") for j in js if j.get("애매")))
        lo, hi = s["체감목표"]
        if d is not None and not (lo <= d <= hi):
            fix.append(f"[난도 밖] {d:.1f} (목표 {lo}~{hi})")
        if d is not None and ad is not None and d - ad > cfg["난도"]["닻대비_상한"]:
            fix.append(f"[닻보다 어려움] {d:.1f} vs 닻 {ad:.1f}")
        at = anchor_t.get(s["닻"])
        mt = sum(secs) / len(secs) if secs else None
        if mt is not None and at and mt < at * 0.6 and d is not None and ad is not None and d < ad - 0.4:
            fix.append(f"[닻보다 얕음] 풀이 {mt:.0f}초 vs 닻 {at:.0f}초, 난도 {d:.1f} vs {ad:.1f} (v0.2)")
        jc = ans["C"].get(fn)
        if jc is not None:
            rows_c.append((fn, n, jc.get("답") == k["정답"]))
        for j in js:
            if j.get("걸림"):
                fix.append("[걸림] " + j["걸림"])
        rows.append({"번호": n, "갈래": s["갈래"], "정답": k["정답"], "답": [j.get("답") for j in js], "확신": conf,
                     "난도": d, "닻난도": ad, "풀이초": secs, "고칠것": fix})
        out.append(f"| {n} | {s['갈래']} | {k['정답']} | {', '.join(str(j.get('답')) for j in js)} | {conf} | "
                   f"{'' if d is None else f'{d:.1f}'} / {'' if ad is None else f'{ad:.1f}'} / {lo}~{hi} | "
                   f"{'' if not secs else round(sum(secs) / len(secs))} | {'<br>'.join(fix) or '—'} |")
    T_our = sum(sum(r["풀이초"]) / len(r["풀이초"]) for r in rows if r["풀이초"])
    T_anc = sum(v for v in anchor_t.values() if v)
    tot = f"풀이 시간 합: 우리 {T_our:.0f}초 / 닻 {T_anc:.0f}초 ({T_our / T_anc:.0%})" if T_anc else ""
    if T_anc and T_our < T_anc * 0.9:
        tot += " — [회차 얕음] 닻의 90 % 아래(v0.2). 풀이자는 기출도 거의 다 맞히므로 정답률 대신 시간ㆍ걸음으로 본다"
    cl = ""
    if ans["C"]:
        ok_o = [ok for _, _, ok in rows_c]
        ok_a = [ans["C"][fn].get("답") == k["정답"] for fn, k in key.items() if k["종류"] == "닻" and fn in ans["C"]]
        if ok_o and ok_a:
            po, pa = sum(ok_o) / len(ok_o), sum(ok_a) / len(ok_a)
            cl = (f"약한 풀이자 C 정답률: 우리 {po:.0%}({sum(ok_o)}/{len(ok_o)}) / 닻 {pa:.0%}({sum(ok_a)}/{len(ok_a)})"
                  f" — C가 틀린 우리 문항 {[n for _, n, ok in rows_c if not ok]}")
            if po >= 0.95 and pa >= 0.95:
                cl += " [변별 없음] C도 기출을 거의 다 맞힌다 — 정답률 대용으로 못 쓴다(5S2: Haiku 80/80)"
            elif po > pa + 0.1:
                cl += " [회차 쉬움] 닻보다 10 %p 넘게 잘 맞힘"
            elif po < pa - 0.15:
                cl += " [회차 어려움] 닻보다 15 %p 넘게 못 맞힘"
    md = [f"# 블라인드 {tag} — {plan_all['시험']}", "", tot, "", cl, "",
          "| 번호 | 갈래 | 정답 | 풀이자 답 | 확신 | 난도 우리/닻/목표 | 풀이초 | 고칠 것 |", "|---|---|---|---|---|---|---|---|"] + out
    (run / "점검").mkdir(exist_ok=True)
    (run / "점검" / f"{tag}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    save_json(run / "점검" / f"{tag}.json", rows)
    print("\n".join(md))
    nfix = sum(1 for r in rows if r["고칠것"])
    print(f"\n— 고칠 문항 {nfix}/{len(rows)} → engine/지시/고침.md")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["make", "sum"])
    ap.add_argument("run")
    ap.add_argument("tag")
    ap.add_argument("nums", nargs="*", type=int)
    ap.add_argument("--dir", default="draft")
    a = ap.parse_args()
    if a.cmd == "make":
        make(a.run, a.tag, a.nums, a.dir)
    else:
        summarize(a.run, a.tag)


if __name__ == "__main__":
    main()
