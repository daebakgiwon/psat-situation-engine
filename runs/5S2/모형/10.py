# 10번 모형 — 6월(30일), 6/1 월요일, 화분 A ～ C 물 주기와 비료
조건 = {
    "주말미룸": True,      # 물을 줄 날이 토ㆍ일요일이면 다음 월요일
    "실제날부터": True,    # 미룬 뒤 다음 간격은 실제로 물을 준 날부터 센다
}

간격 = {"A": 5, "B": 9, "C": 10}


def 요일(d):
    return (d - 1) % 7          # 0 = 월, 5 = 토, 6 = 일


def 물준날():
    out = {}
    for 이름, g in 간격.items():
        d, L = 1, []
        while d <= 30:
            실제 = d
            if 조건["주말미룸"]:
                while 요일(실제) in (5, 6):
                    실제 += 1
            if 실제 <= 30:
                L.append(실제)
            d = (실제 if 조건["실제날부터"] else d) + g
        out[이름] = L
    return out


def 비료날():
    날 = 물준날()
    return {이름: L[2] for 이름, L in 날.items() if len(L) >= 3}   # 세 번째로 물을 주는 날


def 보기():
    날, 비 = 물준날(), 비료날()
    모든날 = set().union(*날.values())
    return {
        "ㄱ": len(날["A"]) == 2 * len(날["C"]),                       # A 5회, C 3회 → 거짓
        "ㄴ": 비.get("C") in 날["A"],                                  # C 비료 6/22, A도 6/22
        "ㄷ": sum(요일(d) == 0 for d in 날["B"]) == 2,                 # B 6/1, 6/29가 월요일
        "ㄹ": len(모든날) == 8,
    }


if __name__ == "__main__":
    print(물준날(), 비료날(), 보기())
    for c in 조건:
        조건[c] = False
        print(c, "끔:", 물준날(), 보기())
        조건[c] = True
