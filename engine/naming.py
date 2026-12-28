#!/usr/bin/env python3
"""시행 회차 이름과 파일 이름(서준원, 슬랙 #dev-피셋 2026-11-30 두 공지).

1) 파일 이름: 27급수(기본/심화)_과목(상판)_시험지종류(전국)_회차_분류(문제지/해설지)_년월일_최종수정시간_진행단계
   예: 27심화_상판_전국_01회_문제지_261221_1422_최종
   회차는 일정표의 '시행 회차'로 쓴다(구 명칭 X). 이미 구 명칭으로 올린 파일은 두고 다음 수정본부터.
2) [중요] 파일 이름과 함께 문제지 상단, 해설지 빠른정답표, 해설지 총평 페이지 왼쪽 상단의 회차도 같은 시행 회차로.
3) 기존 1회가 ZERO가 되어 회차가 하나씩 당겨졌다. 상판 대응은 engine/data/회차대조.json.

python3 engine/naming.py set 5S4 --round "심화 01회"            # 실행 폴더 plan.json 에 시행 회차를 적는다
python3 engine/naming.py set 5S4 --old "구 2회"                  # 구 명칭으로 찾아 적는다(상판 표)
python3 engine/naming.py show 5S4 --stage "1차 마감"             # 그 단계 파일 이름을 보인다
python3 engine/naming.py table                                   # 상판 시행 회차 ↔ 구 명칭
"""
import argparse
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ENG, load_json, run_dir, save_json  # noqa: E402

KST = timezone(timedelta(hours=9))
과목 = "상판"
학년 = "27"
단계들 = ("1차 마감", "2차 마감", "최종")      # 공지는 '최종마감(인쇄용)', 실제 최종본(12/21)은 '최종'
분류들 = ("문제지", "해설지")


def 대조표():
    return load_json(ENG / "data" / "회차대조.json")[과목]


def 정리(round_):
    """'심화 1회'ㆍ'심화01회'ㆍ'심화 ZERO' → ('심화', '01회'), ('심화', '제로')."""
    s = round_.strip()
    m = re.match(r"^(심화|기본)\s*(.*)$", s)
    if not m:
        raise SystemExit(f"시행 회차는 '심화 01회'ㆍ'기본 제로' 꼴로: {round_}")
    lv, r = m.group(1), m.group(2).strip()
    if re.fullmatch(r"(?i)zero|제로|0+회?", r):
        return lv, "제로"
    n = re.fullmatch(r"(\d+)\s*회?", r)
    if not n:
        raise SystemExit(f"회차 번호를 읽지 못함: {round_}")
    return lv, f"{int(n.group(1)):02d}회"


def 찾기(old):
    """구 명칭(상판) → 시행 회차. 같은 구 명칭이 둘이면 멈춘다."""
    k = re.sub(r"\D", "", old)
    hit = [r for r in 대조표() if re.sub(r"\D", "", r["구명칭"]) == k and r["구명칭"]]
    if len(hit) != 1:
        raise SystemExit(f"상판 구 명칭 '{old}'의 시행 회차가 {len(hit)}개 — 일정표로 확인하고 --round 로 정한다")
    return hit[0]["시행"], hit[0]["구명칭"]


def 시행(plan):
    """plan.json 의 시행 회차(없으면 None)."""
    return plan.get("시행회차")


def 회차표기(plan):
    """문제지 상단ㆍ빠른정답표ㆍ총평 왼쪽 위에 쓰는 회차: '심화 01회'. 시행 회차가 없으면 시험 이름."""
    s = 시행(plan)
    return f"{s['급수']} {s['회차']}" if s else plan["시험"]


def 파일이름(plan, 분류, 단계, when=None):
    s = 시행(plan)
    if not s:
        raise SystemExit("plan.json 에 시행 회차가 없다 — python3 engine/naming.py set <회차> --round '심화 01회'")
    if 분류 not in 분류들:
        raise SystemExit(f"분류는 {분류들}: {분류}")
    t = (when or datetime.now(KST)).astimezone(KST)
    return f"{학년}{s['급수']}_{과목}_{s['시험지']}_{s['회차']}_{분류}_{t:%y%m%d}_{t:%H%M}_{단계}"


def 표기점검(plan, texts):
    """산출물 글에 시행 회차와 다른 회차ㆍ구 명칭이 남았는지. [(어디, 말)]"""
    s = 시행(plan)
    if not s:
        return [("plan", "시행 회차가 없다 — 파일 이름ㆍ상단 회차를 시행 회차로 맞출 수 없음(naming.py set)")]
    out = []
    want = s["회차"]
    for where, t in texts.items():
        if re.search(r"구\s*\d+\s*회|구\s*명칭", t):
            out.append((where, "구 명칭이 들어 있다 — 시행 회차만 쓴다"))
        for m in re.finditer(r"(심화|기본)\s*(\d+회|제로|ZERO)", t):
            got = 정리(m.group(0))
            if got != (s["급수"], want):
                out.append((where, f"'{m.group(0)}' ≠ 시행 회차 '{s['급수']} {want}'"))
    return out


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("set")
    a1.add_argument("run")
    g = a1.add_mutually_exclusive_group(required=True)
    g.add_argument("--round")
    g.add_argument("--old")
    a1.add_argument("--kind", default="전국")
    a2 = sub.add_parser("show")
    a2.add_argument("run")
    a2.add_argument("--stage", default="1차 마감", choices=단계들)
    sub.add_parser("table")
    a = ap.parse_args()
    if a.cmd == "table":
        for r in 대조표():
            print(f"{r['시행']:8} ← {r['구명칭'] or '(신규)':5} {r['담당']:3} 시행 {r['시행일']}" + (f"  ※ {r['_주']}" if r.get("_주") else ""))
        return
    p = run_dir(a.run) / "plan.json"
    plan = load_json(p)
    if a.cmd == "set":
        old = ""
        rnd = a.round
        if a.old:
            rnd, old = 찾기(a.old)
        else:
            k = 정리(rnd)
            old = next((r["구명칭"] for r in 대조표() if 정리(r["시행"]) == k), "")
        lv, r = 정리(rnd)
        plan["시행회차"] = {"급수": lv, "회차": r, "시험지": a.kind, "구명칭": old}
        save_json(p, plan)
        print(f"{a.run}: 시행 회차 {lv} {r}" + (f" (구 명칭 {old}, 파일ㆍ표기에는 쓰지 않음)" if old else ""))
    for k in 분류들:
        print(파일이름(plan, k, getattr(a, "stage", "1차 마감")))


if __name__ == "__main__":
    main()
