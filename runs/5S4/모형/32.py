# 32번 모형 — A국: 지면과 같은 높이의 층을 0층, B국: 1층. 방 번호 백의 자리 = 호텔이 있는 나라의 방식으로 센 층.
# 사람은 어느 나라에 있든 자기 나라 방식으로 층을 말한다.
from itertools import product

조건 = {
    "甲_3층": True,      # 甲: 나는 3층에 묵었어.
    "乙_3층": True,      # 乙: 나도 3층에 묵었어.
    "다른층": True,      # 乙: 엘리베이터에서 서로 다른 층에 내렸다.
    "甲_방302": True,    # 甲: 내 방은 302호였어.
}


def 센층(나라, 높이):          # 높이: 지면과 같은 높이의 층을 0으로 둔 실제 높이
    return 높이 if 나라 == "A" else 높이 + 1


def 모든경우():
    out = []
    for 호텔, 甲국, 乙국 in product("AB", repeat=3):
        for h甲, h乙 in product(range(0, 9), repeat=2):
            if 조건["甲_3층"] and 센층(甲국, h甲) != 3:
                continue
            if 조건["乙_3층"] and 센층(乙국, h乙) != 3:
                continue
            if 조건["다른층"] and h甲 == h乙:
                continue
            if 조건["甲_방302"] and 센층(호텔, h甲) != 3:
                continue
            if 센층(호텔, h甲) < 1 or 센층(호텔, h乙) < 1:   # 방 번호 백의 자리는 1 이상
                continue
            out.append(dict(호텔=호텔, 甲국=甲국, 乙국=乙국, h甲=h甲, h乙=h乙, 乙방=센층(호텔, h乙)))
    return out


def 보기():
    S = 모든경우()
    # ㄱ. 乙이 묵은 방 번호의 백의 자리 수는 3이 아니다.
    ㄱ = bool(S) and all(c["乙방"] != 3 for c in S)
    # ㄴ. 甲과 乙 가운데 A국 사람이 더 높은 층에 묵었다.
    def ㄴ판정(c):
        a = [k for k in ("甲", "乙") if c[k + "국"] == "A"]
        if len(a) != 1:
            return False
        o = "乙" if a[0] == "甲" else "甲"
        return c["h" + a[0]] > c["h" + o]
    ㄴ = bool(S) and all(ㄴ판정(c) for c in S)
    # ㄷ. 호텔이 B국에 있다면, 乙은 甲보다 낮은 층에 묵었다.
    T = [c for c in S if c["호텔"] == "B"]
    ㄷ = bool(T) and all(c["h乙"] < c["h甲"] for c in T)
    return {"ㄱ": ㄱ, "ㄴ": ㄴ, "ㄷ": ㄷ}


if __name__ == "__main__":
    for c in 모든경우(): print(c)
    print(보기())
    for k in 조건:
        조건[k] = False; print(k, 보기()); 조건[k] = True
