# 15번 모형 — 두 차례 평가 점수 추론
# 지원자 甲ㆍ乙ㆍ丙, 평가마다 1 ～ 10점 자연수, 한 평가 안에서 세 점수는 서로 다름.
# 조건 1: 두 평가 점수의 합이 세 사람 모두 같다.
# 조건 2: 첫 번째 평가 최고점 10점, 두 번째 평가 최고점 8점.
# 조건 3: 두 번째 평가 점수 합 ＝ 첫 번째 평가 점수 합 － 1.
# 조건 4: 첫 번째 평가에서 甲 < 乙, 두 번째 평가에서 丙 < 乙.
from itertools import product

점수 = range(1, 11)


def 경우들():
    for s1 in product(점수, repeat=3):
        if len(set(s1)) < 3 or max(s1) != 10:
            continue
        for s2 in product(점수, repeat=3):
            if len(set(s2)) < 3 or max(s2) != 8:
                continue
            if len({a + b for a, b in zip(s1, s2)}) != 1:
                continue
            if sum(s2) != sum(s1) - 1:
                continue
            if not (s1[0] < s1[1] and s2[2] < s2[1]):
                continue
            yield s1, s2


def 모든해():
    return [s2[1] for _, s2 in 경우들()]


def 답():
    해 = 모든해()
    assert len(set(해)) == 1
    return 해[0]


def 전부():
    return list(경우들())
