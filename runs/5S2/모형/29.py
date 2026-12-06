# 29번 모형 — 매일 저녁: 3의 배수면 1/3 꺼냄, 아니면 5개 넣음. 나흘 뒤 48개, 넣은 날은 하루.
# 거꾸로 모든 앞 상태를 따진다(각 날 앞 상태는 많아야 둘이라 빠짐이 없다).
def 하루(n):
    return (n - n // 3, "꺼냄") if n % 3 == 0 else (n + 5, "넣음")

def 앞상태(y):
    out = []
    if y % 2 == 0 and (3 * y // 2) % 3 == 0 and 하루(3 * y // 2)[0] == y:
        out.append(3 * y // 2)
    if y - 5 > 0 and (y - 5) % 3 != 0 and 하루(y - 5)[0] == y:
        out.append(y - 5)
    return out

def 후보():
    층 = [48]
    for _ in range(4):
        층 = [p for y in 층 for p in 앞상태(y)]
    return sorted(set(층))

def 모든해():
    out = []
    for n in 후보():
        x, 넣은날 = n, 0
        for _ in range(4):
            x, a = 하루(x)
            넣은날 += a == "넣음"
        if x == 48 and 넣은날 == 1:
            out.append(n)
    # 겹검사: 앞으로 1 ～ 2000을 모두 돌려도 같다
    brute = []
    for n in range(1, 2001):
        x, k = n, 0
        for _ in range(4):
            x, a = 하루(x)
            k += a == "넣음"
        if x == 48 and k == 1:
            brute.append(n)
    assert brute == out
    return out

def 답():
    s = 모든해()
    assert len(s) == 1
    return s[0]

def 오답값():
    return {"①": "넣은 날 조건 없이 나오는 해(월ㆍ수ㆍ목 넣음)",
            "②": "넣은 날 조건 없이 나오는 해(화ㆍ수 넣음)",
            "③": "넣은 날 조건 없이 나오는 해(월ㆍ화 넣음)",
            "④": "수요일 처리 전의 수에서 멈춤"}
