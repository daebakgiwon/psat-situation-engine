# 31번 모형 — 녹차ㆍ보리차 티백 10개씩을 한 통에 섞음, 12일 동안 하루 하나씩 꺼내 마심
# '전날과 같은 차를 마신 날' = 2일째부터 12일째까지 가운데 그 전날과 같은 차를 마신 날
from itertools import product

일수 = 12
처음 = {"녹": 10, "보": 10}

조건 = {
    "ㄱ_남은수": True,   # ㄱ의 가정: 녹차 3개, 보리차 5개가 남음
    "ㄴ_남은수": True,   # ㄴ의 가정: 녹차 2개, 보리차 6개가 남음
    "ㄴ_같은날3": True,  # ㄴ의 가정: 전날과 같은 차를 마신 날이 3일
    "ㄷ_같은날4": True,  # ㄷ의 가정: 전날과 같은 차를 마신 날이 4일
}


def 모든차례():
    out = []
    for p in product("녹보", repeat=일수):
        if p.count("녹") <= 처음["녹"] and p.count("보") <= 처음["보"]:
            out.append(p)
    return out


def 같은날(p):
    return sum(1 for a, b in zip(p, p[1:]) if a == b)


def 남은(p):
    return 처음["녹"] - p.count("녹"), 처음["보"] - p.count("보")


def 보기():
    S = 모든차례()
    # ㄱ. 녹차 3개, 보리차 5개가 남았다면, 전날과 같은 차를 마신 날이 하루 이상 있었다.
    A = [p for p in S if (not 조건["ㄱ_남은수"]) or 남은(p) == (3, 5)]
    ㄱ = all(같은날(p) >= 1 for p in A)
    # ㄴ. 녹차 2개, 보리차 6개가 남았고 전날과 같은 차를 마신 날이 3일이었다면, 1일째와 12일째에 모두 녹차를 마셨다.
    B = [p for p in S if ((not 조건["ㄴ_남은수"]) or 남은(p) == (2, 6)) and ((not 조건["ㄴ_같은날3"]) or 같은날(p) == 3)]
    ㄴ = bool(B) and all(p[0] == "녹" and p[-1] == "녹" for p in B)
    # ㄷ. 전날과 같은 차를 마신 날이 4일이었다면, 1일째와 12일째에 마신 차는 서로 다르다.
    C = [p for p in S if (not 조건["ㄷ_같은날4"]) or 같은날(p) == 4]
    ㄷ = bool(C) and all(p[0] != p[-1] for p in C)
    return {"ㄱ": ㄱ, "ㄴ": ㄴ, "ㄷ": ㄷ}


if __name__ == "__main__":
    print(보기())
    for c in 조건:
        조건[c] = False; print(c, 보기()); 조건[c] = True
