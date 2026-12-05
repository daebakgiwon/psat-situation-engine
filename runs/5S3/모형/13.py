# 13번 모형 — 마을 투표 결과에서 투표자 추론
# 甲 ～ 戊 5명이 A, B, C 세 안에 1 ～ 3순위를 매긴다.
# 1차: 각자 1순위 안에 투표, 3표 이상이면 채택. 아니면 가장 적게 얻은 안을 빼고 2차 투표,
# 각자 남은 두 안 가운데 순위가 높은 안에 투표, 많이 얻은 안 채택.
# <상황>: 2차 투표에서 B안 채택. 甲 3순위 C, 乙 2순위 C, 丙 1순위 A,
#        丁의 3순위 안은 2차 투표에 오르지 못함, 戊는 2차에서 채택되지 않은 안에 투표.
from itertools import permutations, product

사람 = "甲乙丙丁戊"
순위표 = list(permutations("ABC"))
조건 = {"B채택": True, "甲": True, "乙": True, "丙": True, "丁": True, "戊": True}


def 투표(표):
    첫 = [p[0] for p in 표]
    수 = {x: 첫.count(x) for x in "ABC"}
    if max(수.values()) >= 3:
        return None  # 1차에서 채택 — 2차 투표가 없다
    빠진 = min(수, key=수.get)  # 3표 이상이 없으면 2ㆍ2ㆍ1 뿐이라 가장 적은 안은 하나
    남은 = [x for x in "ABC" if x != 빠진]
    둘째 = [min(남은, key=p.index) for p in 표]
    채택 = max(남은, key=둘째.count)
    return 첫, 둘째, 채택, 빠진


def 경우들():
    out = []
    for 표 in product(순위표, repeat=5):
        r = 투표(표)
        if r is None:
            continue
        첫, 둘째, 채택, 빠진 = r
        if 조건["B채택"] and 채택 != "B":
            continue
        if 조건["甲"] and 표[0][2] != "C":
            continue
        if 조건["乙"] and 표[1][1] != "C":
            continue
        if 조건["丙"] and 표[2][0] != "A":
            continue
        if 조건["丁"] and 표[3][2] != 빠진:
            continue
        if 조건["戊"] and 둘째[4] == 채택:
            continue
        out.append((표, 첫, 둘째))
    return out


def 모든해():
    해 = []
    for 표, 첫, 둘째 in 경우들():
        바꾼 = [사람[i] for i in range(5) if 첫[i] != 둘째[i]]
        해.append(바꾼[0] if len(바꾼) == 1 else "".join(바꾼))
    return 해


def 답():
    s = set(모든해())
    return s.pop() if len(s) == 1 else sorted(s)


if __name__ == "__main__":
    for 표, 첫, 둘째 in 경우들():
        print(["".join(p) for p in 표], "".join(첫), "".join(둘째))
    print(답())
