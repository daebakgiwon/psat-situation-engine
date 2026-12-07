# 13번 모형 — 회의 좌석과 대화
# 탁자 한쪽에 의자 3개(0줄: 자리 0,1,2), 반대쪽에 3개(1줄: 자리 3,4,5). 자리 k와 k+3이 마주 본다.
# 5명(甲 ～ 戊)이 한 명씩 앉고 의자 하나는 빈다.
# 보임: 맞은편 줄의 사람은 모두 보인다. 같은 줄에서는 바로 옆 의자의 사람만 보인다(빈 의자 너머는 안 보임).
from itertools import permutations

사람 = "甲乙丙丁戊"
갑, 을, 병, 정, 무 = range(5)


def 줄(s):
    return s // 3


def 칸(s):
    return s % 3


def 맞은편(s):
    return (s + 3) % 6


def 보임(a, b):
    if 줄(a) != 줄(b):
        return True
    return abs(칸(a) - 칸(b)) == 1


def 옆(a, b):
    return 줄(a) == 줄(b) and abs(칸(a) - 칸(b)) == 1


def 빈자리(w):
    return (set(range(6)) - set(w)).pop()


def 모두보임(w, x):
    return all(보임(w[x], w[y]) for y in range(5) if y != x)


def 맞음(w):
    return (모두보임(w, 갑)                      # 甲: 나를 뺀 네 사람이 모두 보인다
            and 모두보임(w, 을)                  # 乙: 나도 네 사람이 모두 보인다
            and 옆(w[병], w[갑])                 # 丙: 甲의 바로 옆 의자
            and 맞은편(w[무]) == w[을])          # 戊: 내 맞은편에 乙


def 모든경우():
    return [w for w in permutations(range(6), 5) if 맞음(w)]


def 선지판정(w):
    return [
        줄(w[갑]) == 줄(w[을]),                                  # ① 甲과 乙은 같은 줄
        맞은편(w[병]) == w[정],                                  # ② 丙의 맞은편에 丁
        옆(w[무], 빈자리(w)),                                     # ③ 戊의 바로 옆 의자가 빔
        not 보임(w[정], w[무]),                                   # ④ 丁에게 戊가 보이지 않음
        sum(모두보임(w, x) for x in range(5)) == 3,               # ⑤ 네 사람이 모두 보이는 사람은 3명
    ]


def 선지():
    W = 모든경우()
    assert W
    판 = [선지판정(w) for w in W]
    # 선지마다 모든 경우에 같은 판정이어야 한다(확정)
    for i in range(5):
        assert len({p[i] for p in 판}) == 1, i
    return 판[0]


def 모든해():
    # 경우마다 다섯 선지의 참ㆍ거짓 — 모두 같아야 옳은 선지가 하나로 확정된다
    return [선지판정(w) for w in 모든경우()]


if __name__ == "__main__":
    for w in 모든경우():
        print({사람[i]: w[i] for i in range(5)}, "빈자리", 빈자리(w))
    print(선지())
