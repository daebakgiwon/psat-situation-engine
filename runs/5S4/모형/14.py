# 14번 모형 — 산책로 가로등 감지 점등
# 가로등 1 ～ 10번, 50 m 간격. 사람이 가로등 아래를 지나면 그 가로등과 바로 이웃한 가로등이 켜지고,
# 켜진 때부터 3분이 지나면 꺼진다(그 사이 다시 켜지면 그때부터 3분). 예: 7시 1분에 켜지면 7시 4분에 꺼짐.
# 甲: 7시 0분 1번에서 출발, 분속 50 m(1분에 가로등 하나)로 10번까지. 
# 乙: 7시 1분 ～ 7시 5분 가운데 어느 정각 분에 10번에서 출발, 분속 100 m(30초에 하나)로 1번까지.
# 7시 8분 30초에 켜져 있는 가로등 수의 최댓값 - 최솟값.
from fractions import Fraction as F

N = 10
T = F(17, 2)
조건 = {"이웃도 켜짐": True, "3분 뒤 꺼짐(끝 시각 제외)": True, "乙 출발 범위": True}


def 감지(t):
    d = [(F(k - 1), k) for k in range(1, N + 1)]                    # 甲: 1번에서 0분, k번에서 k-1분
    for j in range(N):                                              # 乙: 10번에서 t분, 30초마다 하나씩
        d.append((t + F(j, 2), N - j))
    return d


def 켜진수(t):
    on = set()
    for s, k in 감지(t):
        if 조건["3분 뒤 꺼짐(끝 시각 제외)"]:
            ok = T - 3 < s <= T
        else:
            ok = T - 3 <= s <= T
        if ok:
            이웃 = (k - 1, k, k + 1) if 조건["이웃도 켜짐"] else (k,)
            on |= {j for j in 이웃 if 1 <= j <= N}
    return len(on)


def 출발들():
    return range(1, 6) if 조건["乙 출발 범위"] else range(2, 6)


def 답():
    c = [켜진수(t) for t in 출발들()]
    return max(c) - min(c)


def 켜짐집합(d):
    on = set()
    for s, k in d:
        if T - 3 < s <= T:
            on |= {j for j in (k - 1, k, k + 1) if 1 <= j <= N}
    return on


def 오답값():
    조건["3분 뒤 꺼짐(끝 시각 제외)"] = False
    a = 답()                                   # ① 꺼지는 시각에도 켜져 있다고 봄
    조건["3분 뒤 꺼짐(끝 시각 제외)"] = True
    조건["이웃도 켜짐"] = False
    b = 답()                                   # ④ 지나간 가로등만 켜진다고 봄
    조건["이웃도 켜짐"] = True
    # ② 乙의 속력을 甲과 같은 분속 50 m로 읽음
    c = []
    for t in range(1, 6):
        d = [(F(k - 1), k) for k in range(1, N + 1)] + [(t + F(j), N - j) for j in range(N)]
        c.append(len(켜짐집합(d)))
    # ⑤ 두 사람이 켠 가로등 수를 겹치는 것까지 따로 세어 더함
    e = []
    for t in range(1, 6):
        d1 = [(F(k - 1), k) for k in range(1, N + 1)]
        d2 = [(t + F(j, 2), N - j) for j in range(N)]
        e.append(len(켜짐집합(d1)) + len(켜짐집합(d2)))
    return {"①": a, "②": max(c) - min(c), "④": b, "⑤": max(e) - min(e)}


if __name__ == "__main__":
    print([켜진수(t) for t in range(1, 6)], 답(), 오답값())
    for c in 조건:
        조건[c] = False
        print(c, "끔 →", 답())
        조건[c] = True
