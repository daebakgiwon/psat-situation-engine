#!/usr/bin/env python3
"""형식 설계 — 트랙(5급 40ㆍ7급 25)의 자리표를 짜고 실행 폴더를 만든다.

python3 engine/plan.py 5S1 --track 5급 --exam "PSAT 상황판단 심화 모의 1회"
python3 engine/plan.py 7S1 --track 7급 --exam "PSAT 상황판단 기본 모의 1회" --seed 3
python3 engine/plan.py 5S1 --track 5급 --exam … --slots '17=2025-SJ5-17,36=2026-SJ5-36'   # 몇 자리 닻을 직접 정함
python3 engine/plan.py 5S1 --track 5급 --exam … --slots 2026                            # 모든 자리를 2026 닻으로
python3 engine/plan.py 5S4 --track 5급 --exam … --round "심화 01회"                      # 시행 회차(파일 이름ㆍ상단 회차, naming.py)

자리마다 최근 3회(2024ㆍ2025ㆍ2026) 같은 번호 기출 가운데 그 자리의 갈래(config 자리표)에 드는 것을
연도무게(2026이 가장 무겁다)로 하나 골라 닻으로 삼고, 묶음규칙(회의록에서 온 것: 11~15 사례ㆍ반례 합답 둘,
16~18ㆍ36~38 선정 등)을 채울 때까지 다시 뽑는다. 세트 두 문항은 같은 해에서 온다.
→ runs/<이름>/plan.json, 자리표.md, draft/ 모형/
"""
import argparse
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import CIRC, ENG, ENGINE_VERSION, RUNS, config, gichul, gid, save_json  # noqa: E402
import naming  # noqa: E402
from types_ import 제안 as 유형제안  # noqa: E402


def candidates(cfg, n, years, extra_keys, sets_at):
    G = gichul()
    spec = cfg["자리표"]["자리"][str(n)]
    allow = list(spec["갈래"])
    if sets_at is not None:      # 7급: 세트 자리가 해마다 다르다
        if n in sets_at:
            allow = ["세앞"] if n == min(sets_at) else ["세뒤"]
        else:
            allow = [g for g in allow if g not in ("세앞", "세뒤")]
    keys = [f"{y}-{cfg['시험코드']}" for y in years] + list(extra_keys)
    out = []
    for k in keys:
        x = G.get(f"{k}-{n:02d}")
        if x and x["갈래"] in allow:
            out.append(x)
    if not out:      # 같은 번호에 맞는 갈래가 없으면 가까운 번호에서
        pool = [x for x in G.values() if x["엔진 구분"] == cfg["트랙"] and x["학년도"] in years and x["갈래"] in allow]
        pool.sort(key=lambda x: (abs(x["번호"] - n), -x["학년도"]))
        out = pool[:3]
    return out


def weight(cfg, x):
    w = float(cfg["자리표"]["연도무게"].get(str(x["학년도"]), 1.0))
    return w * 0.5 if x["시험 키"] in cfg["자리표"].get("추가후보", []) else w


def has_situation(x):
    return "<상황>" in x["발문"] or "<대화>" in x["발문"] or any(c in (x.get("보기") or "") + (x.get("선지") or "") for c in "甲乙")


def rule_ok(cfg, pick):
    bad = []
    for r in cfg.get("묶음규칙", []):
        xs = [pick[n] for n in r["자리"] if n in pick]
        c = 0
        for x in xs:
            ok = True
            if "갈래" in r and x["갈래"] not in r["갈래"]:
                ok = False
            if "응답" in r and not (x.get("응답 형식") or "").startswith(r["응답"]):
                ok = False
            if r.get("상황") and not has_situation(x):
                ok = False
            c += ok
        if c < r.get("최소", 0) or c > r.get("최대", 99):
            bad.append(r["설명"])
    return bad


def pick_slots(cfg, rng, fixed):
    N = cfg["문항수"]
    years = cfg["자리표"]["후보연도"]
    extra = cfg["자리표"].get("추가후보", [])
    sets = [s["문항"] for s in cfg.get("세트", [])]
    sets_at = None
    if "세트위치" in cfg:      # 7급
        opts = list(cfg["세트위치"]["후보"].items())
        w = [sum(float(cfg["자리표"]["연도무게"].get(str(y), 0.5)) for y in ys) for _, ys in opts]
        s0 = int(rng.choices([k for k, _ in opts], weights=w)[0])
        if fixed.get("_세트"):
            s0 = int(fixed["_세트"])
        sets_at = {s0, s0 + 1}
        sets = [[s0, s0 + 1]]
    C = {n: candidates(cfg, n, years, extra, sets_at) for n in range(1, N + 1)}
    best, best_bad = None, None
    for _ in range(4000):
        pick = {}
        for n in range(1, N + 1):
            if n in fixed:
                pick[n] = gichul()[fixed[n]]
                continue
            cs = C[n]
            pick[n] = rng.choices(cs, weights=[weight(cfg, x) for x in cs])[0]
        for a, b in sets:      # 세트 두 문항은 같은 해 같은 세트
            if b not in fixed:
                sid = pick[a].get("세트 ID")
                mate = [x for x in gichul().values() if sid and x.get("세트 ID") == sid and x["번호"] != pick[a]["번호"]]
                if mate:
                    pick[b] = mate[0]
        bad = rule_ok(cfg, pick)
        if not bad:
            return pick, sets, []
        if best is None or len(bad) < len(best_bad):
            best, best_bad = dict(pick), bad
    return best, sets, best_bad


def ease_numeric_ends(ans, numeric, cap, rng, share=0.27):
    """수치 선지는 오름차순이라 정답이 ①ㆍ⑤면 오답이 모두 한쪽에 몰린다. 기출 5급 2022~2026 수치 선지의
    정답은 ①ㆍ⑤가 17/64(27 %)뿐 — 수치 자리의 ①ㆍ⑤를 다른 자리의 ②ㆍ③ㆍ④와 맞바꿔 그 비율에 맞춘다(v0.3).
    정답 분포는 그대로."""
    def ok(a):
        run = 1
        for i in range(1, len(a)):
            run = run + 1 if a[i] == a[i - 1] else 1
            if run > cap:
                return False
        return True
    limit = round(len(numeric) * share)
    for _ in range(200):
        ends = [i for i in numeric if ans[i] in (1, 5)]
        if len(ends) <= limit:
            break
        i = rng.choice(ends)
        cand = [j for j in range(len(ans)) if j not in numeric and ans[j] in (2, 3, 4)]
        rng.shuffle(cand)
        for j in cand:
            b = list(ans)
            b[i], b[j] = b[j], b[i]
            if ok(b):
                ans[:] = b
                break
    return ans


def gen_answers(N, per, cap, rng, fixed_ans=None):
    for _ in range(20000):
        bag = [i for i in range(1, 6) for _ in range(per)]
        bag += [rng.randint(1, 5) for _ in range(N - len(bag))]
        rng.shuffle(bag)
        run, ok = 1, True
        for i in range(1, N):
            run = run + 1 if bag[i] == bag[i - 1] else 1
            if run > cap:
                ok = False
                break
        if ok:
            return bag
    raise SystemExit("정답 배열을 만들지 못함")


def points(cfg, n):
    for p, ns in cfg["배점"].items():
        if p.startswith("_") or p == "그밖":
            continue
        if n in ns:
            return float(p)
    return float(cfg["배점"]["그밖"])


def grade(cfg, p):
    ps = sorted(float(k) for k in cfg["배점"] if not k.startswith("_") and k != "그밖")
    return "상" if p == ps[-1] else ("하" if p == ps[0] else "중")


def second_anchor(cfg, x, n):
    """같은 갈래ㆍ같은 응답 형식의 다른 해 기출(가까운 번호) — 패킷에 '다른 짜임'으로 붙인다."""
    G = gichul()
    pool = [y for y in G.values() if y["엔진 구분"] == cfg["트랙"] and y["문항 ID"] != x["문항 ID"]
            and y["갈래"] == x["갈래"] and y["응답 형식"] == x["응답 형식"] and 2021 <= y["학년도"] <= 2026]
    pool.sort(key=lambda y: (abs(y["번호"] - n), -y["학년도"]))
    return [y["문항 ID"] for y in pool[:2]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--track", required=True, choices=["5급", "7급"])
    ap.add_argument("--exam", required=True)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--slots", default="")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--round", help="시행 회차 — '심화 01회'ㆍ'기본 제로'(일정표 '시행 회차', 구 명칭 X)")
    ap.add_argument("--old", help="구 명칭으로 시행 회차 찾기(상판 대조표) — '구 2회'")
    a = ap.parse_args()
    cfg = config(a.track)
    N = cfg["문항수"]
    run = RUNS / a.name
    if (run / "plan.json").exists() and not a.force:
        raise SystemExit(f"{run}/plan.json 이 이미 있다(--force 로 덮어씀)")
    seed = a.seed if a.seed is not None else cfg["정답"]["seed"]
    rng = random.Random(seed)
    fixed = {}
    if a.slots.strip() == str(cfg["기준연도"]):
        fixed = {n: gid(cfg["기준연도"], cfg["시험코드"], n) for n in range(1, N + 1)}
        if "세트위치" in cfg:
            fixed["_세트"] = [k for k, ys in cfg["세트위치"]["후보"].items() if cfg["기준연도"] in ys][0]
    else:
        for kv in [s for s in a.slots.split(",") if s.strip()]:
            k, v = kv.split("=")
            fixed[int(k)] = v.strip()
    pick, sets, bad = pick_slots(cfg, rng, fixed)
    ans = gen_answers(N, cfg["정답"]["번호별"], cfg["정답"]["연속_상한"], rng)
    numeric = [n - 1 for n in range(1, N + 1) if str(pick[n].get("응답 형식", "")).startswith("수치")]
    ease_numeric_ends(ans, numeric, cfg["정답"]["연속_상한"], rng)
    set_of = {n: s for s in sets for n in s}
    lo, hi = cfg["길이"]["배율"]
    slots = []
    for n in range(1, N + 1):
        x = pick[n]
        spec = cfg["자리표"]["자리"][str(n)]
        p = points(cfg, n)
        g = grade(cfg, p)
        L = x["지문 글자수"] or 0
        cap = cfg["길이"].get("상한", {}).get(str(n))
        tgt = [round(L * lo), round(L * hi)] if L else [0, 0]
        if cap:
            tgt = [min(tgt[0], cap), min(tgt[1], cap)]
        slots.append({
            "번호": n, "구분": spec["구분"], "갈래": x["갈래"], "유형": 유형제안(x["갈래"]), "요약": spec["요약"],
            "닻": x["문항 ID"], "닻정답": x["정답"], "둘째닻": second_anchor(cfg, x, n),
            "발문": x["발문"], "응답 형식": x["응답 형식"], "선지 형식": x.get("선지 형식"),
            "선지 머리": x.get("선지 머리"), "법조문": bool(x.get("법조문")), "상황": has_situation(x),
            "배점": p, "등급": g, "체감목표": cfg["난도"]["체감"][g],
            "길이": {"닻": L, "목표": tgt, "세트지문_닻": x.get("세트 지문 글자수"),
                   "세트지문_목표": [round((x.get("세트 지문 글자수") or 0) * lo), round((x.get("세트 지문 글자수") or 0) * hi)] if x.get("세트 ID") else None},
            "세트": set_of.get(n), "정답": CIRC[ans[n - 1] - 1],
            "자리지시": cfg.get("자리지시", {}).get(str(n), ""),
        })
    plan = {"이름": a.name, "트랙": a.track, "시험": a.exam, "엔진": ENGINE_VERSION, "seed": seed, "문항수": N,
            "세트": sets, "묶음규칙_못채움": bad, "자리": slots}
    if a.round or a.old:
        rnd, old = naming.찾기(a.old) if a.old else (a.round, "")
        lv, r = naming.정리(rnd)
        if not old:
            old = next((t["구명칭"] for t in naming.대조표() if naming.정리(t["시행"]) == (lv, r)), "")
        plan["시행회차"] = {"급수": lv, "회차": r, "시험지": "전국", "구명칭": old}
    run.mkdir(parents=True, exist_ok=True)
    for d in ("draft", "모형", "packets", "점검"):
        (run / d).mkdir(exist_ok=True)
    save_json(run / "plan.json", plan)
    md = [f"# {a.exam} — 자리표 ({a.track}, seed {seed})", "",
          "| 번호 | 구분 | 갈래 | 유형 | 닻 | 응답 형식 | 배점(등급) | 정답 | 길이 목표 | 요약 |", "|---|---|---|---|---|---|---|---|---|---|"]
    for s in slots:
        md.append(f"| {s['번호']} | {s['구분']} | {s['갈래']} | {s['유형']} | {s['닻']} | {s['응답 형식'][:8]} | {s['배점']}({s['등급']}) | {s['정답']} | "
                  f"{s['길이']['목표'][0]}~{s['길이']['목표'][1]} | {s['요약']} |")
    if bad:
        md += ["", "**묶음규칙을 다 채우지 못함:** " + " / ".join(bad)]
    (run / "자리표.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    from collections import Counter
    print(f"{run} — {N}자리, 갈래 {dict(Counter(s['갈래'] for s in slots))}")
    print(f"  유형(기본값, 문항이 정해지면 report 가 다시 냄) {dict(Counter(s['유형'] for s in slots))}")
    print("  시행 회차: " + (naming.회차표기(plan) if plan.get("시행회차") else "없음 — 제출 전에 python3 engine/naming.py set " + a.name + " --round '심화 NN회'"))
    print(f"  닻 연도 {dict(Counter(s['닻'][:4] for s in slots))}, 정답 {dict(sorted(Counter(s['정답'] for s in slots).items()))}")
    print("  묶음규칙: " + ("모두 채움" if not bad else "못 채움 — " + " / ".join(bad)))
    print(f"다음: 소재 기획(engine/지시/소재기획.md) → runs/{a.name}/소재.json → python3 engine/topics.py {a.name}")


if __name__ == "__main__":
    main()
