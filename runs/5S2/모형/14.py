# 14번 모형 — 도서관 야간 개방 근무 배정
# 월 ～ 일 7일, 필요 인원 월1 화2 수1 목2 금1 토2 일2. 근무 대상 甲 ～ 丁.
# 이틀 연속 근무 금지, 휴가일 근무 금지, 丁은 혼자 근무 불가(필요 인원 1명인 날 근무 불가).
# <상황>: 甲 수요일, 乙 토요일, 丁 목요일 휴가. ㉠ = 丙의 근무일 수.
from itertools import combinations

요일 = "월화수목금토일"
필요 = [1, 2, 1, 2, 1, 2, 2]
사람 = "甲乙丙丁"
갑, 을, 병, 정 = range(4)
휴가 = {갑: {2}, 을: {5}, 병: set(), 정: {3}}


def 날별후보(d):
    out = []
    for c in combinations(range(4), 필요[d]):
        if any(d in 휴가[p] for p in c):
            continue
        if 필요[d] == 1 and 정 in c:  # 丁은 혼자 근무할 수 없다
            continue
        out.append(frozenset(c))
    return out


def 모든배정():
    해 = []

    def 채움(d, 배정):
        if d == 7:
            해.append(tuple(배정))
            return
        for c in 날별후보(d):
            if 배정 and 배정[-1] & c:  # 이틀 연속 근무 금지
                continue
            채움(d + 1, 배정 + [c])

    채움(0, [])
    return 해


def 답():
    수 = [sum(병 in x for x in a) for a in 모든배정()]
    return (min(수), max(수))


if __name__ == "__main__":
    S = 모든배정()
    print(len(S), 답())
    for a in S:
        if sum(병 in x for x in a) in 답():
            print(" ".join(요일[d] + "".join(사람[p] for p in sorted(a[d])) for d in range(7)))
