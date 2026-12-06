# 9번 모형 — 길이 300 m 복도, 甲은 한쪽 끝(0 m)에서 분속 60 m, 乙은 반대쪽 끝(300 m)에서 분속 20 m, 30분간 왕복
from fractions import Fraction as F

L, VA, VB, T = 300, 60, 20, 30
OA, OB = 0, L   # 출발 위치를 왕복 경로상의 이동거리로 나타냄(乙은 300 m 지점에서 0 m 쪽으로 출발)


def 위치(v, o, t):
    d = (v * t + o) % (2 * L)
    return d if d <= L else 2 * L - d


def 방향(v, o, t):
    d = (v * t + o) % (2 * L)
    return 1 if d < L else -1


def 사건():
    꺾임 = {F(0), F(T)}
    for v, o in ((VA, OA), (VB, OB)):
        k = 1
        while True:
            t = F(k * L - o, v)
            if t >= T:
                break
            if t > 0:
                꺾임.add(t)
            k += 1
    꺾임 = sorted(꺾임)
    out = {}
    for a, b in zip(꺾임, 꺾임[1:]):
        m = (a + b) / 2
        da, db = 방향(VA, OA, m), 방향(VB, OB, m)
        rel = da * VA - db * VB
        if rel == 0:
            continue
        t = a + F(위치(VB, OB, a) - 위치(VA, OA, a), rel)
        if a <= t <= b and 0 < t:
            assert t not in 꺾임, "복도 끝이나 끝 시각에서 만나면 애매하다"
            out[t] = "마주침" if da != db else "앞지름"
    return out


def 모든해():
    e = 사건().values()
    return [[sum(1 for k in e if k == "마주침"), sum(1 for k in e if k == "앞지름")]]


def 답():
    return 모든해()[0]
