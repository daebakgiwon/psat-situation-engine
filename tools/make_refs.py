#!/usr/bin/env python3
"""기출 엑셀 → 엔진이 읽는 참고 파일 (커밋하지 않는다).

python3 tools/make_refs.py refs/xlsx/gichul.xlsx
  → refs/기출.jsonl   문항 한 줄씩(엑셀 '기출통합'의 칸 + 세트 지문 + 갈래)
    refs/기출_원문_전체.txt  '원문_' 시트를 이어 붙인 말뭉치(소재 겹침 검사용)
    refs/갈래.json     {문항 ID: 갈래}
"""
import json
import sys
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from label import label  # noqa: E402


def main():
    src = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "refs/xlsx/gichul.xlsx")
    wb = openpyxl.load_workbook(src, read_only=True)
    rows = list(wb["기출통합"].iter_rows(values_only=True))
    H = rows[0]
    srows = list(wb["세트지문"].iter_rows(values_only=True))
    S = {r[0]: dict(zip(srows[0], r)) for r in srows[1:]}
    fix = json.load(open(ROOT / "engine/data/갈래_수정.json", encoding="utf-8"))
    out, lab = [], {}
    for r in rows[1:]:
        d = dict(zip(H, r))
        for k in ("학년도", "번호", "표 수", "그림 수", "지문 글자수", "보기 글자수"):
            d[k] = int(d[k]) if d.get(k) not in (None, "") else 0
        if d.get("세트 ID") and d["세트 ID"] in S:
            d["세트 지문"] = S[d["세트 ID"]]["세트 지문"]
            d["세트 지문 글자수"] = int(S[d["세트 ID"]]["지문 글자수"] or 0)
        d["갈래"] = fix.get(d["문항 ID"]) or label(d)
        d["갈래_손"] = d["문항 ID"] in fix
        lab[d["문항 ID"]] = d["갈래"]
        out.append(d)
    (ROOT / "refs").mkdir(exist_ok=True)
    with open(ROOT / "refs/기출.jsonl", "w", encoding="utf-8") as f:
        for d in out:
            f.write(json.dumps(d, ensure_ascii=False, default=str) + "\n")
    json.dump(lab, open(ROOT / "refs/갈래.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    corp = []
    for s in wb.sheetnames:
        if s.startswith("원문_"):
            for row in wb[s].iter_rows(values_only=True):
                corp.append(" ".join(str(c) for c in row if c is not None))
    (ROOT / "refs/기출_원문_전체.txt").write_text("\n".join(corp), encoding="utf-8")
    by = {}
    for d in out:
        by.setdefault(d["엔진 구분"], 0)
        by[d["엔진 구분"]] += 1
    print(f"refs/기출.jsonl {len(out)}문항 {by} · 손 표시 {sum(d['갈래_손'] for d in out)} · 원문 {len(corp)}줄")


if __name__ == "__main__":
    main()
