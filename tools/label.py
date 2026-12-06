"""기출 갈래 표시 — 상황판단 열 갈래.

법조  조문 내용 판단(선지가 조문을 그대로 묻거나 말을 바꿔 묻는 '말장난')
법적  조문 적용(甲ㆍ乙 사례, <상황>)
법글  법ㆍ제도를 줄글로 풀어 쓴 지문(2026-SJ5-25 국민연금)
텍스트  줄글 일치ㆍ간단한 추론(6ㆍ26번)
셈    아주 쉬운 미지수ㆍ부등식(2026-SJ5-07ㆍ08)
규칙  규칙을 읽고 적용ㆍ계산
선정  기준 여럿으로 대상을 고름(겉속판ㆍGIS: 겉조건으로 거르고 판정조건으로 가림)
퀴즈  경우의 수ㆍ논리ㆍ패턴, 사례ㆍ반례 찾기 합답
세앞ㆍ세뒤  세트 앞(일치)ㆍ뒤(<상황> 적용)

기계 표시(label)에 engine/data/갈래_수정.json(2024~2026 손 표시)을 덮는다.
"""
import re

SEL = re.compile(r"(선정|선택할|선택한|선발|지정될|파견|합격자|이용할|구매할|입주기업|대상으로 지정)")
QUIZ = re.compile(r"(가능한|최소|최대|최솟값|최댓값|확정|순서로 옳은|순위|반드시)")
GALLAE = ("법조", "법적", "법글", "텍스트", "셈", "규칙", "선정", "퀴즈", "세앞", "세뒤")


def label(r):
    st = r["발문"]
    t = r.get("지문") or ""
    opts = (r.get("보기") or "") + (r.get("선지") or "")
    rf = r.get("응답 형식") or ""
    tables = int(r.get("표 수") or 0)
    L = int(r.get("지문 글자수") or 0)
    if r.get("세트 ID"):
        return "세앞" if L == 0 and "<상황>" not in st else "세뒤"
    if r.get("법조문"):
        return "법적" if ("甲" in opts or "乙" in opts or "<상황>" in st) else "법조"
    lawish = len(re.findall(r"(하여야 한다|할 수 있다|해야 한다|법률|조례|지급한다|부과)", t))
    if SEL.search(st) and rf.startswith(("대상", "짝짓", "수치")) and (tables or L > 350):
        return "선정"
    if rf.startswith(("진술", "합답")) and L >= 380 and tables == 0 and not re.search(r"(○|－|<표|\[표)", t[:400]) and "甲" not in opts:
        return "법글" if lawish >= 3 else "텍스트"
    if rf.startswith("수치") and L <= 260 and r["번호"] <= 10:
        return "셈"
    if rf.startswith(("합답", "진술")) and re.search(r"(라면|더라도|경우)", opts) and L < 420:
        return "퀴즈" if QUIZ.search(opts) or L < 300 else "규칙"
    if QUIZ.search(st) or L < 260:
        return "퀴즈"
    return "규칙"
