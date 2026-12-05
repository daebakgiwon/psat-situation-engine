# 13번 모형 — 회의실 예약번호(앞 번호＝회의실 번호, 뒤 번호＝그 회의실 그날 접수 차례)
# 한 부서는 같은 날 같은 회의실을 두 번 이상 예약할 수 없다. 회의실마다 하루 4건까지.
# <상황> 부서별 예약 건수: A 3, B 2, C 2, D 2, E 1
from itertools import combinations, permutations, product

건수 = {"A": 3, "B": 2, "C": 2, "D": 2, "E": 1}
회의실 = (1, 2, 3)
상한 = 4


def 경우들():
    부서 = list(건수)
    for 고름 in product(*[list(combinations(회의실, 건수[d])) for d in 부서]):
        방 = {r: [d for d, c in zip(부서, 고름) if r in c] for r in 회의실}
        if any(len(v) > 상한 for v in 방.values()):
            continue
        for 차례 in product(*[list(permutations(방[r])) for r in 회의실]):
            번호 = {d: [] for d in 부서}
            for r, o in zip(회의실, 차례):
                for i, d in enumerate(o):
                    번호[d].append((r, i + 1))
            yield 번호


U = list(경우들())


def 있음(l, 앞, 뒤):
    return any((앞, 뒤) in v for v in l.values())


def 뒤개수(l, k):
    return sum(1 for v in l.values() for t in v if t[1] == k)


def 보기():
    ㄱ = min(뒤개수(l, 3) for l in U) == 2
    S = [l for l in U if 있음(l, 1, 4) and 있음(l, 2, 4)]
    ㄴ = bool(S) and all(any(t[0] == 3 for t in l["E"]) for l in S)
    S = [l for l in U if all(t[1] == 3 for t in l["A"])]
    ㄷ = bool(S) and all(뒤개수(l, 4) == 1 for l in S)
    return {"ㄱ": ㄱ, "ㄴ": ㄴ, "ㄷ": ㄷ}


def 반례_나():
    return next(l for l in U if 있음(l, 1, 4) and 있음(l, 2, 4) and l["E"][0][0] != 3)
