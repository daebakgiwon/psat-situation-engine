"""이미 제출한 회차(engine/data/제출회차/*.json)와 소재 겹침 검사(사용자 2026-12-07).

- 법: 조 제목이 같은 조문을 쓰면 겹침([고침]).
- 기본(7급) 회차('겹침': '느슨')는 가벼운 겹침을 허용한다(사용자 2026-12-21 '기본은 살짝 겹치는 정도는 괜찮아'):
  같은 조문 제목이 둘 이상일 때만 [고침], 하나면 [참고], 소재 낱말 대조는 하지 않는다.
- 소재: 제출 회차 문항 제목의 낱말(2자 이상, 흔한 말 뺌)이 우리 소재에 나오거나 앞 두 글자가 같으면 [참고]
  (주차권 ↔ 주차장). 낱말 대조는 거칠어서, 같은 소재인지는 소재 기획 단계에서 목록을 보고 판단한다(지시/소재기획.md).
"""
import json
import re
from pathlib import Path

D = Path(__file__).resolve().parent / "data" / "제출회차"
STOP = {"선정", "배정", "계산", "규칙", "방식", "지원", "시간", "순서", "설치", "대상", "요금", "기간", "조치", "배치",
        "선택", "점검", "결과", "정의", "청구", "허가", "신고", "놀이", "게임", "높이", "길이", "일정", "사업", "관측",
        "변환", "조사", "식별", "교환", "넘기기", "깔기", "포장", "운반", "입장", "심사", "위촉", "수선비", "부부감액",
        "지위승계", "상실", "시점", "결격", "보관", "승계", "손해배상", "보증보험", "보상금", "구조금",
        "최소", "최솟값", "최댓값", "점수", "기준", "경우의", "추론", "역추론", "찾기", "따지기", "나누기", "대기", "차례",
        "시각", "비용", "세트", "앞)", "뒤)", "횟수", "가능한", "고르기", "합산", "역산", "주기"}


GENERIC = {"과태료", "벌칙", "정의", "목적", "적용 범위", "다른 법률과의 관계", "수수료", "청문", "양벌규정"}


def load():
    out = []
    for p in sorted(D.glob("*.json")):
        r = json.loads(p.read_text(encoding="utf-8"))
        for it in r["문항"]:
            key = f"{r['시행회차']}(구 {r['회차']})" if r.get("시행회차") else r["회차"]
            out.append((key, dict(it, _느슨=r.get("겹침") == "느슨")))
    return out


def words(title):
    t = re.sub(r"\(\d\)", "", title)
    return [w for w in re.split(r"[\sㆍ·,]+", t) if len(w) >= 2 and w not in STOP]


def check(x):
    """x: 문항 draft. [(수준, 말)]"""
    res = []
    mine = (x.get("소재") or "") + " " + (x.get("틀") or "")
    law = (x.get("지문") or "") + (x.get("세트지문") or "")
    my_titles = set(re.findall(r"제[○□△◇☆0-9]+조\(([^)]+)\)", law))
    for key, it in load():
        same = (my_titles & set(it["조제목"])) - GENERIC
        if it["_느슨"]:
            if same:
                lvl = "[고침]" if len(same) >= 2 else "[참고]"
                res.append((lvl, f"{key} {it['번호']}번({it['소재']})과 같은 조문: {sorted(same)} (기본 회차 — 가벼운 겹침 허용, 같은 조문 둘 이상만 고침)"))
            continue
        if same:
            res.append(("[고침]", f"{key} {it['번호']}번({it['소재']})과 같은 조문: {sorted(same)}"))
            continue
        for w in words(it["소재"]):
            if w in mine:
                res.append(("[참고]", f"{key} {it['번호']}번({it['소재']})과 소재 낱말 '{w}' — 같은 소재인지 사람이 본다"))
                break
            if len(w) >= 3 and w[:2] in mine:
                res.append(("[참고]", f"{key} {it['번호']}번({it['소재']})과 비슷한 낱말 '{w[:2]}'"))
                break
    return res
