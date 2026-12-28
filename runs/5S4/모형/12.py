# 12번 모형 — 보드게임 점수 카드(같은 색 세 장은 두 배, 연속 숫자 세 장은 +10, 겹치면 큰 쪽)
# 카드: 빨강ㆍ파랑ㆍ노랑, 숫자 1 ～ 9(같은 색ㆍ같은 숫자 카드는 한 장뿐).
# 점수: 세 장씩 묶음을 만들어(한 장은 한 묶음에만) 가장 높게 계산한 값. 묶지 않은 카드는 숫자만큼.
from itertools import combinations

조건 = {"한 장 한 묶음": True, "겹치면 큰 쪽": True, "같은 색 두 배": True, "연속 +10": True}

색 = {"R": "빨강", "B": "파랑", "Y": "노랑"}
甲 = [("R", 2), ("R", 3), ("B", 4), ("R", 5), ("B", 6), ("R", 7)]
乙_앎 = [("B", 1), ("B", 2), ("B", 3), ("R", 4), ("R", 8)]
모든카드 = [(c, n) for c in "RBY" for n in range(1, 10)]


def 묶음값(g):
    cs = {c for c, n in g}
    ns = sorted(n for c, n in g)
    S = sum(ns)
    v = []
    if 조건["같은 색 두 배"] and len(cs) == 1:
        v.append(2 * S)
    if 조건["연속 +10"] and ns[1] == ns[0] + 1 and ns[2] == ns[1] + 1:
        v.append(S + 10)
    if not v:
        return None
    if len(v) == 2 and not 조건["겹치면 큰 쪽"]:
        return 2 * S                      # 큰 쪽 규칙을 모르고 같은 색 규칙만 적용
    return max(v)


def 점수(h):
    best = [sum(n for c, n in h)]

    def rec(rest, used_groups, acc):
        best[0] = max(best[0], acc + sum(n for c, n in rest))
        pool = rest if 조건["한 장 한 묶음"] else h
        for g in combinations(pool, 3):
            if g in used_groups:
                continue
            if not 조건["한 장 한 묶음"] and used_groups and g <= used_groups[-1]:
                continue
            v = 묶음값(g)
            if v is None:
                continue
            if 조건["한 장 한 묶음"]:
                r = [x for x in rest if x not in g]
                rec(r, used_groups + [g], acc + v)
            else:   # 한 장을 여러 묶음에 넣을 수 있다고 읽음: 묶인 카드는 낱장 점수에서 뺀다
                gs = used_groups + [g]
                inn = {x for gg in gs for x in gg}
                val = sum(묶음값(gg) for gg in gs) + sum(n for x in h if x not in inn for n in [x[1]])
                best[0] = max(best[0], val)
                if len(gs) < 3:
                    rec(rest, gs, 0)
    rec(list(h), [], 0)
    return best[0]


def 乙점수표():
    return {x: 점수(乙_앎 + [x]) for x in 모든카드 if x not in 乙_앎}


def 보기():
    a = 점수(甲)
    표 = 乙점수표()
    ㄱ = a == 42
    ㄴ = all(v > a for (c, n), v in 표.items() if c == "R" and n > 4)
    ㄷ = 표[("R", 2)] > a                 # 빨강 2이면 乙이 甲보다 높다(44 대 49 → 거짓; 甲을 42로 보면 참)
    return {"ㄱ": ㄱ, "ㄴ": ㄴ, "ㄷ": ㄷ}


if __name__ == "__main__":
    print("甲", 점수(甲))
    print({색[c] + str(n): v for (c, n), v in 乙점수표().items()})
    print(보기())
    for c in 조건:
        조건[c] = False
        print(c, "끔 →", 보기(), 점수(甲))
        조건[c] = True
