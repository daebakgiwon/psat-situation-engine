# 35번 모형 — 7분ㆍ11분 모래시계, 뒤집기는 시작할 때와 어느 한 모래시계의 모래가 다 떨어지는 순간에만,
# 뒤집은 횟수는 두 모래시계 합해 5번 이하. 재기를 마치는 때 = 어느 한 모래시계의 모래가 다 떨어지는 순간.
분 = (7, 11)
한도 = 5

def 잴수있는시간():
    잰 = set()
    # 상태: (지난 시간, 위 칸에 남은 모래의 분, 뒤집은 횟수)
    쌓 = [(0, (0, 0), 0)]
    본 = set()
    while 쌓:
        t, 위, f = 쌓.pop()
        if (t, 위, f) in 본:
            continue
        본.add((t, 위, f))
        for 뒤 in ((0, 0), (1, 0), (0, 1), (1, 1)):
            k = sum(뒤)
            if f + k > 한도:
                continue
            if t == 0 and k == 0:          # 시작할 때 하나 이상 뒤집는다
                continue
            새 = tuple(분[i] - 위[i] if 뒤[i] else 위[i] for i in range(2))   # 뒤집으면 떨어진 만큼이 위로
            흐름 = [x for x in 새 if x > 0]
            if not 흐름:
                continue
            d = min(흐름)                   # 다음에 어느 한 모래시계의 모래가 다 떨어지는 때
            T = t + d
            잰.add(T)
            쌓.append((T, tuple(max(0, x - d) for x in 새), f + k))
    return sorted(잰)

def 모든해():
    return 잴수있는시간()

선지값 = (16, 19, 20, 24, 26)   # 선지의 시간(분)

def 답():
    v = [t for t in 선지값 if t in 잴수있는시간()]
    return v[0] if len(v) == 1 else None
