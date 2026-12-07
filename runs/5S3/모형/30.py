# 30번 모형 — 동창 모임 연락: 장소는 甲만, 날짜는 乙만 안다. 나머지 丙 ～ 己 4명은 둘 다 모른다.
# 연락은 1 : 1 통화로만 하고, 통화한 두 사람은 그때까지 아는 것을 서로 모두 알려 준다.
# 甲과 乙은 서로 통화할 수 없다. 6명 모두가 장소와 날짜를 알게 되기까지 통화 횟수의 최솟값(너비 우선 탐색).
import itertools
from collections import deque

조건 = {"甲乙 통화 못 함": True, "서로 모두 알려 줌": True}
사람 = "甲乙丙丁戊己"
처음 = (1, 2, 0, 0, 0, 0)          # 1 = 장소, 2 = 날짜


def 최소(甲乙금지=None, 양방향=None, 따로=False):
    if 甲乙금지 is None:
        甲乙금지 = 조건["甲乙 통화 못 함"]
    if 양방향 is None:
        양방향 = 조건["서로 모두 알려 줌"]
    다 = 3
    q = deque([(처음, 0)])
    본 = {처음}
    while q:
        s, d = q.popleft()
        if all(x == 다 for x in s):
            return d
        for i, j in itertools.permutations(range(6), 2):
            if 甲乙금지 and {i, j} == {0, 1}:
                continue
            if 양방향 and not 따로 and i > j:
                continue
            t = list(s)
            if 따로:                      # 오답 재현: 한 통화에 소식 하나만 한쪽으로 전한다고 봄
                for b in (1, 2):
                    if s[i] & b and not s[j] & b:
                        u = list(s)
                        u[j] |= b
                        u = tuple(u)
                        if u not in 본:
                            본.add(u)
                            q.append((u, d + 1))
                continue
            if 양방향:
                t[i] = t[j] = s[i] | s[j]
            else:                          # 건 사람이 받은 사람에게만 알려 줌
                t[j] = s[i] | s[j]
            t = tuple(t)
            if t not in 본:
                본.add(t)
                q.append((t, d + 1))
    return None


def 답():
    return 최소()


def 오답값():
    return {"①": 최소(甲乙금지=False),       # 甲과 乙이 통화할 수 없다는 조건을 놓침 → 甲乙 통화 1 + 4 = 5
            "③": "甲 → 丙(장소), 乙 → 丁(날짜)으로 따로 퍼뜨린 뒤 丙ㆍ丁이 통화하고, 남은 甲ㆍ乙ㆍ戊ㆍ己에게 한 통화씩 해 3 + 4 = 7로 셈(가장 적은 차례를 찾지 않음)",
            "④": "장소ㆍ날짜를 둘 다 모르는 4명이 두 가지를 따로 들어야 한다고 보아 4명 × 2통화 = 8",
            "⑤": 최소(따로=True)}             # 한 통화에 소식 하나만 전한다고 봄 → 장소 5통화 + 날짜 5통화 = 10


if __name__ == "__main__":
    print(답(), 오답값())
    for c in 조건:
        조건[c] = False
        print(c, "끔 →", 답())
        조건[c] = True
