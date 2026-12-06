# 11번 모형 — 사다리 타기. 세로줄 1 ～ 4번, 이웃한 두 세로줄 사이에 가로줄(높이가 모두 다름).
# 위에서부터 가로줄을 만날 때마다 그 가로줄이 잇는 두 세로줄의 사람이 자리를 맞바꾼다.
# 甲 ～ 丁은 1 ～ 4번에서 출발. 도착 번호를 본다.
from itertools import product, combinations

사람 = "甲乙丙丁"
조건 = {"이웃줄만": True}
최대 = 6   # 가로줄 수 6개까지 모두 나열(보기 판정에 필요한 것은 4개까지)


def 가로줄들():
    if 조건["이웃줄만"]:
        return [(i, i + 1) for i in range(4 - 1)]
    return list(combinations(range(4), 2))


def 도착(줄들):
    """줄들: 위에서부터 차례로 그어진 가로줄 (왼쪽 세로줄, 오른쪽 세로줄). 사람별 도착 번호(0부터)."""
    자리 = list(range(4))          # 자리[세로줄] = 지금 그 세로줄에 있는 사람
    for a, b in 줄들:
        자리[a], 자리[b] = 자리[b], 자리[a]
    return {자리[k]: k for k in range(4)}


def 사다리(n):
    return [list(s) for s in product(가로줄들(), repeat=n)]


def 보기():
    # ㄱ. 가로줄이 2개이면, 출발한 번호와 같은 번호에 도착하는 사람이 반드시 있다.
    ㄱ = all(any(도착(s)[p] == p for p in range(4)) for s in 사다리(2))
    # ㄴ. 가로줄이 3개이면, 출발한 번호와 다른 번호에 도착하는 사람이 반드시 있다.
    ㄴ = all(any(도착(s)[p] != p for p in range(4)) for s in 사다리(3))
    # ㄷ. 甲이 4번에 도착하려면 가로줄이 4개 이상 있어야 한다.
    ㄷ = all(n >= 4 for n in range(최대 + 1) for s in 사다리(n) if 도착(s)[0] == 3)
    # ㄹ. 甲이 4번에, 丁이 1번에 도착했다면 가로줄은 5개 이상이다.
    된다 = [n for n in range(최대 + 1) for s in 사다리(n) if 도착(s)[0] == 3 and 도착(s)[3] == 0]
    ㄹ = bool(된다) and min(된다) >= 5
    return {"ㄱ": ㄱ, "ㄴ": ㄴ, "ㄷ": ㄷ, "ㄹ": ㄹ}


if __name__ == "__main__":
    print(보기())
    print("ㄱ 반례:", [s for s in 사다리(2) if all(도착(s)[p] != p for p in range(4))][:2])
    print("ㄷ 반례:", [s for s in 사다리(3) if 도착(s)[0] == 3])
    print("ㄹ 최소:", [s for s in 사다리(5) if 도착(s)[0] == 3 and 도착(s)[3] == 0][:3])
