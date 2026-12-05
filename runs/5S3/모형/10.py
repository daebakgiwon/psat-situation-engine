# 10번 모형 — 15층 건물 엘리베이터. 6층에서 甲 탑승(9층), 乙 5→10, 丙 11→3, 丁 8→13 호출
조건 = {"처음방향": True, "방향유지": True}
사람 = {"乙": (5, 10), "丙": (11, 3), "丁": (8, 13)}


def 운행(끝층까지=False, 양끝=False, 丁목적층빠뜨림=False, 처음아래=False):
    위치 = 6
    안 = {"甲": 9}
    호출 = dict(사람)
    이동 = 0
    방향 = 1 if not 처음아래 else -1
    if not 조건["처음방향"]:
        방향 = None   # 처음 방향 규칙이 없으면 가장 가까운 요청부터
    while 안 or 호출:
        def 요청층():
            s = set(안.values()) | {v[0] for v in 호출.values()}
            return s
        S = 요청층()
        if not 조건["방향유지"] or 방향 is None:
            목표 = min(S, key=lambda f: (abs(f - 위치), f))
            방향 = 1 if 목표 > 위치 else -1
            if not 조건["방향유지"]:
                이동 += abs(목표 - 위치); 위치 = 목표
                for p in [p for p, f in 안.items() if f == 위치]:
                    del 안[p]
                for p in [p for p, v in 호출.items() if v[0] == 위치]:
                    안[p] = 호출.pop(p)[1]
                    if 丁목적층빠뜨림 and p == "丁":
                        del 안[p]
                continue
        앞 = [f for f in S if (f - 위치) * 방향 > 0]
        if not 앞:
            if 끝층까지 and (방향 == 1 or 양끝):
                끝 = 15 if 방향 == 1 else 1
                if 위치 != 끝:
                    이동 += abs(끝 - 위치); 위치 = 끝
                    continue
            방향 = -방향
            continue
        위치 += 방향
        이동 += 1
        for p in [p for p, f in 안.items() if f == 위치]:
            del 안[p]
        for p in [p for p, v in 호출.items() if v[0] == 위치]:
            안[p] = 호출.pop(p)[1]
            if 丁목적층빠뜨림 and p == "丁":
                del 안[p]
    return 이동


def 답():
    return 운행()


def 오답값():
    return {
        "①": 운행(처음아래=True),          # 가까운 5층 호출 쪽(아래)으로 먼저 움직인다고 봄 → 19
        "②": 운행(丁목적층빠뜨림=True),    # 丁이 누를 13층을 빠뜨려 11층에서 방향을 바꿈 → 20
        "④": 운행(끝층까지=True),          # 위로는 15층까지 간 뒤에야 방향을 바꾼다고 봄 → 28
        "⑤": 운행(끝층까지=True, 양끝=True),  # 15층과 1층 끝까지 간 뒤에야 방향을 바꾼다고 봄 → 32
    }
