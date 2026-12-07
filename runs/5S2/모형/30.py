# 30번 모형 — 네 팀을 사무실 2 ～ 5에 배치하는 24가지를 모두 따진다
import itertools
상자 = {"A": 8, "B": 5, "C": 3, "D": 6}
현재 = {"A": 1, "B": 2, "C": 3, "D": 4}

def 배치들():
    for p in itertools.permutations([2, 3, 4, 5]):
        yield dict(zip("ABCD", p))

def P(b):
    return sum(상자[t] * abs(b[t] - 현재[t]) for t in 상자) * 10000

def Q(b):
    return sum(상자[t] * abs(b[t] - 현재[t]) for t in 상자) * 5000 + 40000 * sum(b[t] != 현재[t] for t in 상자)

def 최소(f):
    bs = sorted(배치들(), key=f)
    assert f(bs[0]) < f(bs[1])      # 최소 배치가 하나뿐
    return bs[0]

def 보기():
    갑, 을 = 최소(P), 최소(Q)
    return {
        "ㄱ": 갑["D"] == 4 and 을["D"] == 4,
        "ㄴ": P(갑) == Q(을),
        "ㄷ": 을["B"] == 5,
        "ㄹ": Q(갑) - Q(을) == 20000,
    }
