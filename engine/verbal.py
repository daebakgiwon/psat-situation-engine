#!/usr/bin/env python3
"""언어논리 기출ㆍ제출 회차와 글 문항 소재 대조 (v0.5, 사용자 2026-12-28).

상황판단의 글 문항(텍스트ㆍ세트ㆍ법 줄글)은 같은 수험생이 같은 날 푸는 언어논리와
소재가 너무 겹치지 않는 것이 좋다.

  python3 engine/verbal.py build [언어논리 엔진 저장소]   # 참고 파일 만들기
  python3 engine/verbal.py check <회차>                  # 글 자리만 대 보기 (topics.py 도 부른다)

만드는 것
  refs/언어논리_기출.jsonl          5급(2017～2026)ㆍ7급 기출 지문 — 기출 원문이라 커밋하지 않는다(.gitignore)
  engine/data/언어논리_제출.json    해안이 낸 언어논리 회차의 번호ㆍ소재ㆍ지문 — 우리 원고라 커밋한다

원본
  /mnt/project-files/언어논리_기출/ (PSAT_5급_언어논리_기출통합데이터_LEET동형.xlsx, 7급_언어논리_통합데이터.xlsx)
  언어논리 엔진 저장소(daebakgiwon/psat-verbal-engine)의 engine/data/제출/_목록.json 중 종류 '제출'
  /mnt/project-files/언어논리_참고/PSAT_7급_언어논리_기본Zero_25문항.xlsx (기본 제로)

기준(상황판단 겹침 원칙과 같음)
  5급 기출ㆍ심화 제출 회차: 핵심낱말 둘 이상(셋이면 둘, 넷이면 셋)이 한 지문에 함께 나오면 [언어논리?]
  7급 기출ㆍ기본 회차: 핵심낱말이 모두 나올 때만(가벼운 겹침 허용)
  모두 [참고] — 사람이 보고 같은 소재(같은 사건ㆍ제도ㆍ현상ㆍ실험)면 바꾼다.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REFS = ROOT / "refs"
GICHUL = REFS / "언어논리_기출.jsonl"
SUBMIT = ROOT / "engine" / "data" / "언어논리_제출.json"
SRC = Path("/mnt/project-files/언어논리_기출")
EXTRA = Path("/mnt/project-files/언어논리_참고")

# 글 자리(이 갈래만 대 본다)
GEUL = ("텍스트", "세앞", "세뒤", "법글")

# 언어논리 저장소의 옛 이름 → 시행 회차(확인된 것만)
NAMES = {
    "샘플2회": "전국 2회(샘플 2회)",
    "심화4회": "심화 03회(구 4회)",
    "심화6회": "심화 05회(구 6회)",
    "심화7회": "심화 07회(구 8회)",
    "심화5회수정본": "심화 5회 수정본(시행 회차 미확인)",
}


def _xlsx(path, sheet=None):
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True)
    ws = wb[sheet] if sheet else wb[wb.sheetnames[0]]
    rows = ws.iter_rows(values_only=True)
    head = [str(h) for h in next(rows)]
    return [dict(zip(head, r)) for r in rows]


def build(repo):
    REFS.mkdir(exist_ok=True)
    n5 = n7 = 0
    with open(GICHUL, "w", encoding="utf-8") as f:
        for r in _xlsx(SRC / "PSAT_5급_언어논리_기출통합데이터_LEET동형.xlsx", "기출통합"):
            if not r.get("문항 ID"):
                continue
            f.write(json.dumps({"id": r["문항 ID"], "급": "5급", "소재": r.get("소재") or "",
                                "지문": " ".join(str(r.get(k) or "") for k in ("지문", "보기"))},
                               ensure_ascii=False) + "\n")
            n5 += 1
        for r in _xlsx(SRC / "7급_언어논리_통합데이터.xlsx", "문항"):
            if not r.get("문항ID"):
                continue
            f.write(json.dumps({"id": "7급-" + str(r["문항ID"]), "급": "7급", "소재": "",
                                "지문": " ".join(str(r.get(k) or "") for k in ("공통지문", "지문", "보기/자료"))},
                               ensure_ascii=False) + "\n")
            n7 += 1
    out = []
    repo = Path(repo)
    for e in json.load(open(repo / "engine/data/제출/_목록.json", encoding="utf-8")):
        if e.get("종류") != "제출":
            continue
        d = repo / e["폴더"]
        if (d / "done").is_dir():
            d = d / "done"
        for p in sorted(d.glob("[0-9][0-9].json")):
            x = json.load(open(p, encoding="utf-8"))
            out.append({"회차": NAMES.get(e["이름"], e["이름"]), "겹침": "엄격", "번호": x.get("번호") or int(p.stem),
                        "소재": x.get("소재") or "", "지문": x.get("지문") or ""})
    zero = EXTRA / "PSAT_7급_언어논리_기본Zero_25문항.xlsx"
    if zero.exists():
        for r in _xlsx(zero):
            if r.get("번호"):
                out.append({"회차": "기본 제로", "겹침": "느슨", "번호": int(r["번호"]),
                            "소재": r.get("소재") or "", "지문": str(r.get("지문") or "")})
    SUBMIT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    rounds = sorted({x["회차"] for x in out})
    print(f"기출 5급 {n5}ㆍ7급 {n7} → {GICHUL.relative_to(ROOT)}")
    print(f"제출 {len(out)}문항 {rounds} → {SUBMIT.relative_to(ROOT)}")


_G = _S = None


def _load():
    global _G, _S
    if _G is None:
        _G = [json.loads(l) for l in open(GICHUL, encoding="utf-8")] if GICHUL.exists() else []
        _S = json.load(open(SUBMIT, encoding="utf-8")) if SUBMIT.exists() else []
    return _G, _S


def _has(k, blob):
    """낱말이 있거나, 띄어 쓴 낱말이면 붙여 쓴 꼴이나 그 조각이 모두 있으면 나온 것으로 본다."""
    if k in blob or k.replace(" ", "") in blob:
        return True
    parts = [w for w in k.split() if len(w) >= 2]
    return len(parts) > 1 and all(w in blob for w in parts)


def check(t, 갈래):
    """글 자리 하나를 대 본다 → ['[언어논리 기출?] …', '[언어논리 제출?] …']"""
    if 갈래 not in GEUL:
        return []
    kw = [k for k in (t.get("핵심낱말") or []) if len(k) >= 2]
    if len(kw) < 2:
        return []
    G, S = _load()
    need = max(2, len(kw) - 1)
    notes = []
    hits = []
    for x in G:
        blob = x["소재"] + " " + x["지문"]
        c = sum(_has(k, blob) for k in kw)
        if c >= (need if x["급"] == "5급" else len(kw)):
            hits.append((x["id"], c))
    if hits:
        hits.sort(key=lambda h: -h[1])
        notes.append("[언어논리 기출?] " + ", ".join(f"{i}({c})" for i, c in hits[:3]))
    hits = []
    for x in S:
        blob = x["소재"] + " " + x["지문"]
        c = sum(_has(k, blob) for k in kw)
        if c >= (need if x["겹침"] == "엄격" else len(kw)):
            hits.append((f"{x['회차']} {x['번호']}번({x['소재'][:18]})", c))
    if hits:
        hits.sort(key=lambda h: -h[1])
        notes.append("[언어논리 제출?] " + ", ".join(f"{i}" for i, c in hits[:3]))
    return notes


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    if sys.argv[1] == "build":
        build(sys.argv[2] if len(sys.argv) > 2 else "/home/user/psat-verbal-engine")
        return
    if sys.argv[1] == "check":
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from common import load_json, run_dir
        run = run_dir(sys.argv[2])
        plan = load_json(run / "plan.json")
        T = load_json(run / "소재.json")
        if not GICHUL.exists():
            print("refs/언어논리_기출.jsonl 이 없다 — python3 engine/verbal.py build")
        for s in plan["자리"]:
            t = T.get(str(s["번호"])) or {}
            if s["갈래"] in GEUL:
                ns = check(t, s["갈래"])
                print(f"{s['번호']:02d} {s['갈래']:3} {t.get('소재', '')[:36]}" + ("  " + " ".join(ns) if ns else "  —"))


if __name__ == "__main__":
    main()
