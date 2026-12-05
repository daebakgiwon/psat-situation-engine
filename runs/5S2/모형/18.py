# 18번 모형 — 소관 공문만, 여유 일수(남은 일수 − 소요 일수) 적은 차례, 같으면 먼저 접수, 긴급은 맨 앞
공문 = {  # 접수일(5월), 소관, 남은 일수, 소요 일수, 긴급
    "A": (7, True, 8, 2, False),
    "B": (5, True, 7, 3, False),
    "C": (6, True, 9, 5, False),
    "D": (8, True, 12, 4, True),
    "E": (4, False, 6, 4, False),
}


def 순서(긴급규칙=True, 제외=True, 여유=True):
    대상 = [k for k, v in 공문.items() if v[1] or not 제외]
    key = lambda k: ((not 공문[k][4]) if 긴급규칙 else 0,
                     공문[k][2] - 공문[k][3] if 여유 else 공문[k][2], 공문[k][0])
    return sorted(대상, key=key)


def 답():
    return 순서()[2]


if __name__ == "__main__":
    print(순서(), 순서(긴급규칙=False), 순서(제외=False), 순서(여유=False))
