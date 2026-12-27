"""36 산불 감시 카메라의 사각지대(GIS) — 6 × 6 격자 지도에서 새 카메라 후보 A ～ E 가운데
사각지대를 가장 많이 줄이는 곳을 고른다. 카메라는 같은 행ㆍ같은 열로 3칸 이내를 감시하고,
능선 칸 너머는 감시하지 못한다(능선 칸 자체는 감시). 마을 칸은 사각지대에 넣지 않는다."""

조건 = {
    "차단": True,     # 능선 칸 너머는 감시하지 못한다
    "경계": True,     # '3칸 이내'는 3칸째를 포함
    "마을": True,     # 마을 칸은 사각지대에 넣지 않는다
    "겉": True,       # 기존 카메라와 같은 행ㆍ열에는 두지 않는다
    "중복": True,     # 줄어드는 사각지대 = 새로 감시되는 사각지대 칸(기존 카메라와 겹치는 칸은 빼고)
    "동점": True,     # 같으면 기존 카메라에서 더 먼 곳(끄면 가까운 곳)
}

# 행ㆍ열은 1부터. 칸의 바탕(숲 '.', 능선 '▲', 마을 '◎')과 카메라ㆍ후보 위치를 따로 둔다.
바탕 = [
    "......",
    ".▲◎...",
    "...▲..",
    ".◎.▲..",
    "...▲..",
    "..▲...",
]
기존 = (3, 6)
후보 = {"A": (6, 1), "B": (4, 5), "C": (1, 1), "D": (3, 1), "E": (5, 3)}
선지 = {"①": "A", "②": "B", "③": "C", "④": "D", "⑤": "E"}
R, Cn = 6, 6


def 칸(r, c):
    return 바탕[r - 1][c - 1]


def 감시(p):
    r, c = p
    범위 = 3 if 조건["경계"] else 2
    s = {p}
    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for k in range(1, 범위 + 1):
            rr, cc = r + dr * k, c + dc * k
            if not (1 <= rr <= R and 1 <= cc <= Cn):
                break
            s.add((rr, cc))
            if 조건["차단"] and 칸(rr, cc) == "▲":
                break
    return s


def 대상():
    return {(r, c) for r in range(1, R + 1) for c in range(1, Cn + 1) if not (조건["마을"] and 칸(r, c) == "◎")}


def 점수표():
    t = 대상()
    사각 = t - 감시(기존)
    out = {}
    for n, p in 후보.items():
        if 조건["겉"] and (p[0] == 기존[0] or p[1] == 기존[1]):
            continue
        v = 감시(p) & t
        out[n] = len(v & 사각) if 조건["중복"] else len(v)
    return out, len(사각)


def 거리(n):
    p = 후보[n]
    return abs(p[0] - 기존[0]) + abs(p[1] - 기존[1])


def 답():
    sc, _ = 점수표()
    top = max(sc.values())
    t = [n for n in sc if sc[n] == top]
    t.sort(key=lambda n: -거리(n) if 조건["동점"] else 거리(n))
    if len(t) > 1 and 거리(t[0]) == 거리(t[1]):
        return None
    return t[0]


def 오답값():
    놓침 = {"①": "차단", "②": "중복", "④": "겉", "⑤": "동점"}
    out = {}
    for c, k in 놓침.items():
        조건[k] = False
        out[c] = 답()
        조건[k] = True
    return out


if __name__ == "__main__":
    print(점수표(), 답(), 오답값())
    for n, p in 후보.items():
        print(n, sorted(감시(p) & 대상()), 거리(n))
    print("기존", sorted(감시(기존)))
    for k in 조건:
        조건[k] = False; print(k, 답(), 점수표()[0]); 조건[k] = True
