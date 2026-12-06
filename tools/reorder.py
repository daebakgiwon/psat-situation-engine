#!/usr/bin/env python3
"""글 선지 짧은 것부터 — 정답 자리를 옮겨도 되게(사용자 2026-12-06).

python3 tools/reorder.py <회차> [--dry] [--from-orig]

1) 글 선지(합답ㆍ수치ㆍ이름ㆍ기호ㆍ짝이 아닌 문항)마다, 정답을 k번 자리에 두고 오답은 짧은 것부터 놓을 때의
   길이 역전 수(공백 뺀 글자수)를 k = ①～⑤로 셈한다.
2) 회차 전체 정답 분포가 config 정답.번호별_범위(5급 [6, 9], 7급 [4, 6]) 안이고 같은 번호 연속이
   연속_상한(2) 이하인 조합 가운데 역전 합이 가장 작은 것(같으면 분포가 고른 것)을 고른다.
4) 지문ㆍ발문ㆍ보기에 사람 이름이 없으면 선지에 처음 나오는 차례대로 甲乙丙…로 이름을 다시 붙인다
   (기출 5급 2020～2026 14/14가 이 차례). 해설ㆍ설계메모도 같이 바꾼다.
3) 선지ㆍ정답ㆍ해설(정오판단 차례, 본문의 ①～⑤)ㆍ오답근거ㆍ함정조건ㆍ설계메모(닻 걸음은 그대로)를 고치고
   ①은ㆍ②는 같은 조사를 맞추며, 'ㆍ'로 이은 번호는 차례대로 놓는다. plan.json 자리 정답도 고친다.
"""
import argparse, collections, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from common import config, load_json, run_dir  # noqa: E402

C = "①②③④⑤"
BAT = {"①": "ㄹ", "③": "ㅁ", "甲": "ㅂ", "乙": "ㄹ", "丙": "ㅇ", "丁": "ㅇ", "庚": "ㅇ", "辛": "ㄴ"}  # 받침 있는 것(戊ㆍ己는 없음)
PAIRS = [("은", "는"), ("이", "가"), ("을", "를"), ("과", "와")]
NAMES = "甲乙丙丁戊己庚辛"


def opts(s):
    return [l.strip()[1:].strip() for l in (s or "").split("\n") if l.strip()[:1] in C]


def glen(o):
    return len(re.sub(r"\s", "", o))


def is_text(ops):
    if len(ops) != 5:
        return False
    if any(re.match(r"^[ㄱㄴㄷㄹ](,|$)", o) for o in ops):
        return False
    if all(len(o) <= 12 for o in ops):      # 수치ㆍ이름ㆍ기호ㆍ짧은 짝은 다른 검사가 본다
        return False
    return True


def arrange(L, a, k):
    others = sorted([i for i in range(5) if i != a], key=lambda i: (L[i], i))
    order = others[:k] + [a] + others[k:]
    M = [L[i] for i in order]
    return order, sum(1 for i in range(5) for j in range(i + 1, 5) if M[i] > M[j])


def josa(s):
    def rep(m):
        c, p = m.group(1), m.group(2)
        b = BAT.get(c)
        if p in ("으로", "로"):
            return c + ("으로" if b and b != "ㄹ" else "로")
        a, v = [t for t in PAIRS if p in t][0]
        return c + (a if b else v)
    # 'ㆍ'로 이은 번호를 먼저 차례대로 놓고(뒤에 괄호로 하나씩 대응하는 말이 있으면 손으로 맞춘다), 조사를 맞춘다
    s = re.sub(r"[①-⑤](?:ㆍ[①-⑤])+", lambda m: "ㆍ".join(sorted(m.group(0).split("ㆍ"), key=C.index)), s)
    return re.sub(r"([①-⑤甲乙丙丁戊己庚辛])(으로|로|은|는|이|가|을|를|과|와)(?=[\s,.)'\"’”]|$)", rep, s)


def remap(v, mp):
    if isinstance(v, str):
        return josa("".join(C[mp[C.index(ch)]] if ch in C else ch for ch in v))
    if isinstance(v, list):
        return [remap(x, mp) for x in v]
    if isinstance(v, dict):
        return {(C[mp[C.index(k)]] if k in C else k): remap(x, mp) for k, x in v.items()}
    return v


def apply(x, order):
    mp = {old: order.index(old) for old in range(5)}
    ops = opts(x["선지"])
    x["선지"] = "\n".join(f"{C[k]} {ops[order[k]]}" for k in range(5))
    x["정답"] = C[mp[C.index(x["정답"])]]
    h = x.get("해설") or {}
    jj = h.get("정오판단")
    if isinstance(jj, list) and jj:
        jj = remap(jj, mp)
        if all((e.get("선지") or "x") in C for e in jj):
            jj.sort(key=lambda e: C.index(e["선지"]))
        elif len(jj) == 5:
            jj = [jj[order[k]] for k in range(5)]
        h["정오판단"] = jj
    for k in list(h):
        if k != "정오판단":
            h[k] = remap(h[k], mp)
    for k in ("오답근거", "함정조건"):
        if x.get(k):
            x[k] = remap(x[k], mp)
    sm = x.get("설계메모") or {}
    for k, v in list(sm.items()):
        if "걸음" in k and "닻" in k:
            continue
        if "걸음" in k and isinstance(v, str) and "우리" in v:
            i = v.index("우리")
            sm[k] = v[:i] + remap(v[i:], mp)
        else:
            sm[k] = remap(v, mp)
    return x


def solve(ans, cand, lo, hi, run_cap):
    """cand {번호: {k: 역전}} — 분포ㆍ연속 조건 안에서 역전 합 최소."""
    nums = sorted(cand)
    floor = {n: min(cand[n].values()) for n in nums}
    best = [None]

    def ok_runs(full):
        seq = [full[n] for n in sorted(full)]
        r = 1
        for i in range(1, len(seq)):
            r = r + 1 if seq[i] == seq[i - 1] else 1
            if r > run_cap:
                return False
        return True

    def dfs(i, full, tot):
        if best[0] and tot + sum(floor[n] for n in nums[i:]) > best[0][0]:
            return
        if i == len(nums):
            cnt = collections.Counter(full.values())
            if any(not lo <= cnt[k] <= hi for k in range(5)) or not ok_runs(full):
                return
            key = (tot, max(cnt.values()) - min(cnt.values()))
            if best[0] is None or key < best[0][:2]:
                best[0] = (*key, dict(full))
            return
        n = nums[i]
        for k, c in sorted(cand[n].items(), key=lambda t: t[1]):
            full[n] = k
            dfs(i + 1, full, tot + c)
        full[n] = ans[n]

    dfs(0, dict(ans), 0)
    return best[0]


def rename(x):
    if any(re.search(f"[{NAMES}]", x.get(k) or "") for k in ("지문", "발문", "보기", "세트지문")):
        return False
    seq = []
    for ch in re.findall(f"[{NAMES}]", x.get("선지") or ""):
        if ch not in seq:
            seq.append(ch)
    if "".join(seq) == NAMES[:len(seq)]:
        return False
    mp = {c: NAMES[i] for i, c in enumerate(seq)}
    sub = lambda t: josa("".join(mp.get(ch, ch) for ch in t))

    def walk(v):
        if isinstance(v, str):
            return sub(v)
        if isinstance(v, list):
            return [walk(e) for e in v]
        if isinstance(v, dict):
            return {k: (e if "닻" in k else walk(e)) for k, e in v.items()}
        return v
    for k in ("선지", "해설", "오답근거", "함정조건", "설계메모"):
        if x.get(k):
            x[k] = walk(x[k])
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    run = run_dir(a.run)
    plan = load_json(run / "plan.json")
    cfg = config(plan["트랙"])["정답"]
    lo, hi = cfg.get("번호별_범위", [cfg["번호별"] - 2, cfg["번호별"] + 2])
    items = {int(p.stem): load_json(p) for p in sorted((run / "draft").glob("[0-9][0-9].json"))}
    ans = {n: C.index(x["정답"]) for n, x in items.items()}
    cand, arr = {}, {}
    for n, x in items.items():
        ops = opts(x.get("선지"))
        if not is_text(ops):
            continue
        L = [glen(o) for o in ops]
        arr[n] = {k: arrange(L, ans[n], k) for k in range(5)}
        m = min(v[1] for v in arr[n].values())
        cand[n] = {k: v[1] for k, v in arr[n].items() if v[1] <= m + 2}
    res = solve(ans, cand, lo, hi, cfg["연속_상한"])
    if not res:
        sys.exit(f"분포 {lo}～{hi}ㆍ연속 {cfg['연속_상한']} 안에서 맞출 수 없다")
    tot, spread, full = res
    touched = set()
    cnt = collections.Counter(full.values())
    print(f"글 선지 {len(cand)}문항, 역전 합 {tot}, 분포 {[cnt[k] for k in range(5)]} (①～⑤)")
    print("정답 차례 " + "".join(C[full[n]] for n in sorted(full)))
    for n in sorted(cand):
        order = arr[n][full[n]][0]
        if order == list(range(5)):
            continue
        print(f"  {n:02d} {C[ans[n]]} → {C[full[n]]} (역전 {arr[n][full[n]][1]})")
        if not a.dry:
            apply(items[n], order)
            touched.add(n)
    for n, x in items.items():
        if is_text(opts(x.get("선지"))) and not a.dry and rename(x):
            print(f"  {n:02d} 이름을 선지 차례대로 다시 붙임")
            touched.add(n)
    if not a.dry:
        for n in sorted(touched):
            x = items[n]
            (run / "draft" / f"{n:02d}.json").write_text(json.dumps(x, ensure_ascii=False, indent=1) + "\n")
    if not a.dry:
        for s in plan["자리"]:
            s["정답"] = items[s["번호"]]["정답"]
        (run / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1) + "\n")


if __name__ == "__main__":
    main()
