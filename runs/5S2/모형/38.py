"""38 청년 주거 지원 대상 선정(겉속판) — 지문의 기준을 그대로 옮김."""
from fractions import Fraction as F

중위 = {1: 200, 2: 320, 3: 400}  # 만 원

# 이름: (가구원 수, 본인 명의 주택, 가구 월소득(만 원), 무주택 기간(년), 월 임차료(만 원), 부양가족 수)
신청자 = {
    "甲": (1, False, 180, 6, 72, 0),
    "乙": (1, True, 150, None, 50, 0),
    "丙": (2, False, 320, 5, 96, 1),
    "丁": (3, False, 608, 6, 245, 2),
    "戊": (3, False, 300, 4, 60, 2),
}


def 소득비율(n):
    g, _, s, *_ = 신청자[n]
    return F(s * 100, 중위[g])


def 자격(n):
    return (not 신청자[n][1]) and 소득비율(n) <= 150


def 점수(n):
    g, _, s, 기간, 임차, 부양 = 신청자[n]
    r = 소득비율(n)
    가 = 25 if r <= 50 else 20 if r <= 80 else 15 if r <= 100 else 10 if r <= 120 else 5
    나 = 25 if 기간 >= 5 else 20 if 기간 >= 3 else 15 if 기간 >= 1 else 10
    b = F(임차 * 100, s)
    다 = 25 if b >= 40 else 20 if b >= 30 else 15 if b >= 20 else 10
    라 = 15 if 부양 >= 2 else 10 if 부양 == 1 else 5
    return 가, 나, 다, 라


def 순위키(n):
    가, 나, 다, 라 = 점수(n)
    # 합산 → 무주택 기간 점수 → 임차료 부담 점수 → 부양가족 수
    return (가 + 나 + 다 + 라, 나, 다, 신청자[n][5])


def 답():
    후보 = [n for n in 신청자 if 자격(n)]
    후보.sort(key=순위키, reverse=True)
    assert 순위키(후보[0]) != 순위키(후보[1])
    return 후보[0]


if __name__ == "__main__":
    for n in 신청자:
        print(n, 자격(n), float(소득비율(n)), 점수(n) if 신청자[n][3] is not None else "-")
    print(답())
    # 소득 기준을 놓친 경우
    전체 = sorted([n for n in 신청자 if not 신청자[n][1]], key=순위키, reverse=True)
    print("소득 겉조건 누락 시:", 전체[0])
