# 11번 모형 — 카드 뒤집기 놀이
# 카드 7장이 일렬. 앞면 흰색, 뒷면 검은색. 甲이 몇 장을 검은 면이 보이게 둔다.
# 乙은 한 번에 서로 이웃한 2장을 함께 뒤집는다. 7장 모두 흰 면이 보이면 끝.
# 놀이를 끝낼 수 있는 배치에서 '최소 횟수'를 너비 우선 탐색으로 모두 구한다.
from collections import deque
from itertools import combinations

N = 7
수 = [(i, i + 1) for i in range(N - 1)]  # 이웃한 두 장(0부터 셈)


def 최소횟수표():
    """끝난 상태(모두 흰 면)에서 거꾸로 너비 우선 탐색. 뒤집기는 되돌려도 같은 뒤집기다."""
    끝 = (0,) * N
    거리 = {끝: 0}
    큐 = deque([끝])
    while 큐:
        s = 큐.popleft()
        for a, b in 수:
            t = list(s)
            t[a] ^= 1
            t[b] ^= 1
            t = tuple(t)
            if t not in 거리:
                거리[t] = 거리[s] + 1
                큐.append(t)
    return 거리


def 배치(검은자리):  # 검은자리: 왼쪽부터 1로 셈
    return tuple(1 if i + 1 in 검은자리 else 0 for i in range(N))


def 최소해(s):
    """최소 횟수로 끝내는 뒤집기 모음(이웃한 두 장 i, i+1 → i)을 모두."""
    d = 최소횟수표()[s]
    해 = []
    for 고른 in combinations(range(N - 1), d):
        t = list(s)
        for i in 고른:
            t[i] ^= 1
            t[i + 1] ^= 1
        if not any(t):
            해.append(고른)
    return 해


def 보기():
    거리 = 최소횟수표()
    모든배치 = [tuple((m >> i) & 1 for i in range(N)) for m in range(2 ** N)]
    # ㄱ. 검은 면이 첫째ㆍ넷째ㆍ다섯째ㆍ여섯째 카드에 보이면 최소 횟수는 4번
    ㄱ = 거리.get(배치({1, 4, 5, 6})) == 4
    # ㄴ. 끝낼 수 있는 배치라면 어느 것이든 6번 이하로 끝낼 수 있다
    ㄴ = all(v <= 6 for v in 거리.values())
    # ㄷ. 최소 횟수로 끝내면 한 번도 뒤집히지 않는 카드가 반드시 있다
    def 안뒤집힌카드있음(고른):
        닿은 = set()
        for i in 고른:
            닿은 |= {i, i + 1}
        return len(닿은) < N
    ㄷ = all(all(안뒤집힌카드있음(h) for h in 최소해(s)) for s in 거리)
    # ㄹ. 검은 면이 보이는 카드가 서로 이웃하지 않은 4장이면 적어도 5번 뒤집어야 한다
    대상 = [s for s in 모든배치 if sum(s) == 4 and all(not (s[i] and s[i + 1]) for i in range(N - 1))]
    assert 대상  # 그런 배치가 있다
    ㄹ = all(s in 거리 and 거리[s] >= 5 for s in 대상)
    return {"ㄱ": ㄱ, "ㄴ": ㄴ, "ㄷ": ㄷ, "ㄹ": ㄹ}


if __name__ == "__main__":
    print(보기())
    거리 = 최소횟수표()
    print("끝낼 수 있는 배치", len(거리), "최대", max(거리.values()))
    print("ㄷ 반례:", [s for s in 거리 if any(len({j for i in h for j in (i, i+1)}) == N for h in 최소해(s))])
    print("ㄹ 대상:", [s for s in [tuple((m >> i) & 1 for i in range(N)) for m in range(128)] if sum(s) == 4 and all(not (s[i] and s[i+1]) for i in range(6))], 거리[배치({1,3,5,7})])
