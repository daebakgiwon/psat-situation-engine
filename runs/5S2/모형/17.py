# 17번 모형 — 겉조건(회원 10명 이상ㆍ활동 기간 1년 이상) 뒤 기본점수 + 가점(최대 6) − 감점, 동점이면 회원 수
동아리 = {  # 회원, 기간(개월), 실적, 만족, 연계, 사고, 지연
    "A": (25, 36, 90, 80, 2, 0, 1),
    "B": (30, 12, 85, 90, 2, 0, 2),
    "C": (28, 48, 80, 95, 5, 1, 1),
    "D": (8, 24, 95, 90, 1, 0, 0),
    "E": (12, 10, 90, 95, 1, 0, 0),
}


def 겉(c):
    return c[0] >= 10 and c[1] >= 12


def 점수(c, 상한=True):
    기본 = c[2] * 6 / 10 + c[3] * 4 / 10
    가점 = min(2 * c[4], 6) if 상한 else 2 * c[4]
    return 기본 + 가점 - 3 * c[5] - 1 * c[6]


def 답():
    대상 = [k for k, c in 동아리.items() if 겉(동아리[k])]
    assert len(대상) == 3   # 겉조건으로 둘(D, E)만 지워진다
    best = max(점수(동아리[k]) for k in 대상)
    top = [k for k in 대상 if 점수(동아리[k]) == best]
    top.sort(key=lambda k: -동아리[k][0])
    assert len(top) == 1 or 동아리[top[0]][0] != 동아리[top[1]][0]
    return top[0]


if __name__ == "__main__":
    print({k: (겉(c), 점수(c), 점수(c, False)) for k, c in 동아리.items()}, 답())
