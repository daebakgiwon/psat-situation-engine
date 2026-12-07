# 14번 모형 — 택시 합승 요금 나누기
# 역에서 4, 6, 8, 11, 15 km 떨어진 다섯 곳(한 도로 위). 甲ㆍ乙ㆍ丙이 서로 다른 곳에서 1명씩 내린다.
# 택시 요금 = 기본요금 2,000원 + 1 km마다 1,000원.
# 첫 사람이 내릴 때까지의 요금은 셋이, 그 뒤 둘째 사람이 내릴 때까지 늘어난 요금은 둘이 똑같이 나누고,
# 나머지는 마지막 사람이 낸다.
# 甲은 3,000원을 냈다. 乙은 丙보다 나중에 내렸다. 택시 요금은 모두 15,000원 이하.
from fractions import Fraction
from itertools import permutations

곳 = [4, 6, 8, 11, 15]
조건 = {"기본요금": True, "甲3000원": True, "乙이丙뒤": True, "요금상한": True}


def 요금(d):
    return (2000 if 조건["기본요금"] else 0) + 1000 * d


def 낸돈(자리):
    차례 = sorted(자리, key=자리.get)
    돈 = {x: Fraction(0) for x in 자리}
    앞 = 0
    for k, x in enumerate(차례):
        늘어난 = 요금(자리[x]) - (요금(앞) if 앞 else 0)
        for y in 차례[k:]:
            돈[y] += Fraction(늘어난, 3 - k)
        앞 = 자리[x]
    return 돈


def 乙가능():
    out = set()
    for a, b, c in permutations(곳, 3):
        자리 = {"甲": a, "乙": b, "丙": c}
        돈 = 낸돈(자리)
        if 조건["甲3000원"] and 돈["甲"] != 3000:
            continue
        if 조건["乙이丙뒤"] and not b > c:
            continue
        if 조건["요금상한"] and 요금(max(a, b, c)) > 15000:
            continue
        out.add(돈["乙"])
    return out


def 답():
    s = 乙가능()
    return int(max(s) - min(s))


def 오답값():
    def 끄고(c):
        조건[c] = False
        try:
            return 답()
        finally:
            조건[c] = True
    return {"②": 끄고("기본요금"), "③": 끄고("甲3000원"), "④": 끄고("乙이丙뒤"), "⑤": 끄고("요금상한")}


if __name__ == "__main__":
    print(sorted(乙가능()), 답(), 오답값())
