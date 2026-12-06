# 13번 모형 — 익명 대화방의 '읽지 않은 사람 수'로 메시지를 올린 사람 되짚기
# 乙 ～ 戊가 메시지 1 ～ 6을 올렸다(모두 하나 이상). 甲이 들어가 본 수: 0, 1, 1, 2, 3, 3.
# 사람마다 '마지막으로 읽은 메시지 번호' R(0 ～ 6)을 둔다. 메시지 k의 수 = R < k 인 사람 수.
# 메시지를 올린 사람은 그때 대화방에 있었으므로 그 메시지까지 읽었다(R ≥ k). 甲은 지금 들어가 있어 R = 6.
from itertools import product

사람 = "乙丙丁戊"
표시 = [0, 1, 1, 2, 3, 3]
조건 = {"표시 수": True, "모두 하나 이상": True, "乙 잇달아": True, "丁 모두 0": True, "戊 두 개 떨어짐": True}


def 경우들():
    out = []
    for s in product(range(4), repeat=6):            # s[k] = 메시지 k+1을 올린 사람
        if 조건["모두 하나 이상"] and set(s) != set(range(4)):
            continue
        if 조건["乙 잇달아"] and not any(s[k] == 0 and s[k + 1] == 0 for k in range(5)):
            continue
        if 조건["丁 모두 0"] and any(표시[k] != 0 for k in range(6) if s[k] == 2):
            continue
        if 조건["戊 두 개 떨어짐"]:
            m = [k for k in range(6) if s[k] == 3]
            if len(m) != 2 or m[1] - m[0] == 1:
                continue
        낮 = [max([k + 1 for k in range(6) if s[k] == p] or [0]) for p in range(4)]
        for R in product(*[range(낮[p], 7) for p in range(4)]):
            수 = [sum(1 for r in R if r < k) for k in range(1, 7)]   # 甲(R = 6)은 세지 않는다
            if 조건["표시 수"] and 수 != 표시:
                continue
            out.append((s, R))
    return out


def 모든해():
    return sorted({사람[s[2]] for s, R in 경우들()})


def 답():
    h = 모든해()
    return h[0] if len(h) == 1 else h


if __name__ == "__main__":
    for s, R in 경우들():
        print("".join(사람[x] for x in s), dict(zip(사람, R)))
    print(답())
    for c in 조건:
        조건[c] = False
        print(c, "끔 →", 모든해())
        조건[c] = True
