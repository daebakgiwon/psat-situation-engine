# 10번 모형 — 6월(30일), 6/1 월요일, 화분 A ～ D 물 주기와 비료
def 요일(d):
    return (d - 1) % 7          # 0 = 월, 5 = 토, 6 = 일


화분 = [  # (이름, 간격 함수: 직전에 물을 준 날 → 간격)
    ("A", lambda d: 5),
    ("B", lambda d: 4 if 8 <= d <= 19 else 3),
    ("C", lambda d: 10),
    ("D", lambda d: 4 if d >= 15 else 6),
]


def 물준날():
    out = {}
    for 이름, 간격 in 화분:
        d, L = 1, []
        while d <= 30:
            L.append(d)
            d += 간격(d)
            while 요일(d) in (5, 6):   # 토ㆍ일이면 다음 월요일
                d += 1
        out[이름] = L
    return out


def 비료날():
    날 = 물준날()
    받음 = {}
    for d in range(1, 31):
        후보 = [이름 for 이름, _ in 화분 if 이름 not in 받음 and d in 날[이름] and 날[이름].index(d) >= 2]
        if 후보:
            받음[후보[0]] = d          # 표에서 위에 있는 화분 하나만
    return 받음


def 보기():
    날, 비 = 물준날(), 비료날()
    모든날 = set().union(*날.values())
    return {
        "ㄱ": 비["D"] in 날["A"],                                   # D 비료 6/19, A는 그날 물 없음
        "ㄴ": len(날["B"]) > 2 * len(날["C"]),                      # 8회 > 6
        "ㄷ": sum(비["C"] in L for L in 날.values()) == 3,          # 6/22: A, B, C
        "ㄹ": len(모든날) == 12,
    }
