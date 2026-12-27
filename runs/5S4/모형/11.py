# 11번 모형 — 카페 적립 도장 대화로 甲의 도장 수 맞히기
# 도장 10개를 쿠폰 1장으로 바꾼다. 甲의 도장 a개, 乙의 도장 b개(아직 바꾸지 않음).
# 甲: a를 바꿀 수 있는 만큼 바꾸면 남는 도장 수(a % 10) = 乙이 바꿀 수 있는 쿠폰 수(b // 10)
# 乙: b % 10 = a // 10 / 둘을 모아 바꾸면 따로 바꿀 때보다 쿠폰이 1장 더, 남는 도장 3개
# 甲: 각자 바꾸면 내가 너보다 쿠폰을 1장 더 받는다.
조건 = {"甲 첫말": True, "乙 남는 도장": True, "한 장 더": True, "남는 도장 3": True, "甲 한 장 더": True}
범위 = range(0, 200)


def 맞나(a, b):
    if 조건["甲 첫말"] and a % 10 != b // 10:
        return False
    if 조건["乙 남는 도장"] and b % 10 != a // 10:
        return False
    if 조건["한 장 더"] and (a + b) // 10 != a // 10 + b // 10 + 1:
        return False
    if 조건["남는 도장 3"] and (a + b) % 10 != 3:
        return False
    if 조건["甲 한 장 더"] and a // 10 != b // 10 + 1:
        return False
    return True


def 경우들():
    return [(a, b) for a in 범위 for b in 범위 if 맞나(a, b)]


def 모든해():
    return sorted({a for a, b in 경우들()})


def 답():
    h = 모든해()
    return h[0] if len(h) == 1 else h


def 오답값():
    def 풀기(f):
        s = sorted({a for a in 범위 for b in 범위 if f(a, b)})
        return s
    기본 = lambda a, b: a % 10 == b // 10 and b % 10 == a // 10
    거꾸로 = 풀기(lambda a, b: 기본(a, b) and (a + b) // 10 == a // 10 + b // 10 + 1 and (a + b) % 10 == 3 and b // 10 == a // 10 + 1)
    두뜻 = 풀기(lambda a, b: a % 10 == a // 10 and b % 10 == b // 10 and (a + b) // 10 == a // 10 + b // 10 + 1 and (a + b) % 10 == 3 and a // 10 == b // 10 + 1)
    셋무시 = 풀기(lambda a, b: 기본(a, b) and (a + b) // 10 == a // 10 + b // 10 + 1 and a // 10 == b // 10 + 1)
    return {"①": 거꾸로[0], "③": 두뜻[0], "④": 셋무시[2], "⑤": 셋무시[3]}


if __name__ == "__main__":
    print(경우들(), 답(), 오답값())
    for c in 조건:
        조건[c] = False
        print(c, "끔 →", 모든해()[:8])
        조건[c] = True
