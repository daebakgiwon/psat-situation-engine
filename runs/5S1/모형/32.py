# 32번 모형 — 1 ～ 26의 수를 구분 없이 이어 보내는 암호
from itertools import product

def 해독수(s):
    # s를 1 ～ 26의 수(앞자리 0 없음)로 나누는 방법의 수
    f = [0] * (len(s) + 1)
    f[0] = 1
    for i in range(1, len(s) + 1):
        if s[i - 1] != "0":
            f[i] += f[i - 1]
        if i >= 2 and s[i - 2] != "0" and 10 <= int(s[i - 2:i]) <= 26:
            f[i] += f[i - 2]
    return f[len(s)]

def ㄴ_성립():
    # 글자 1 ～ 5개로 된 모든 글자열을 보내 보고, 받은 수에 0이 있으면 그 바로 앞 숫자가 1 또는 2인지 확인
    for k in range(1, 5):
        for 글자들 in product(range(1, 27), repeat=k):
            s = "".join(map(str, 글자들))
            for j, c in enumerate(s):
                if c == "0" and (j == 0 or s[j - 1] not in "12"):
                    return False
    return True

def 보기():
    return {"ㄱ": 해독수("1111") == 4, "ㄴ": ㄴ_성립(), "ㄷ": 해독수("1020") == 2}
