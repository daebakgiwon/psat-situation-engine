# 35번 모형 — 같은 요일 세 날의 날짜 합 40, 일요일 다섯 번, 첫날ㆍ마지막 날은 일요일 아님
from itertools import combinations
요일 = ["일요일", "월요일", "화요일", "수요일", "목요일", "금요일", "토요일"]

def 모든해():
    해 = []
    for L in (28, 29, 30, 31):
        for w1 in range(7):            # 1일의 요일
            yo = lambda d: (w1 + d - 1) % 7
            일 = [d for d in range(1, L + 1) if yo(d) == 0]
            if len(일) != 5 or yo(1) == 0 or yo(L) == 0:
                continue
            for 세날 in combinations(range(1, L + 1), 3):
                if sum(세날) == 40 and len({yo(d) for d in 세날}) == 1:
                    해.append(요일[yo(세날[0])])
    return 해

def 답():
    h = set(모든해())
    assert len(h) == 1
    return h.pop()
