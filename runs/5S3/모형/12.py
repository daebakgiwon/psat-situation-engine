# 12번 모형 — 도서관 열람실 좌석 예약 규칙
# 운영 9시 ～ 22시. 정각에 예약, 예약 시각부터 3시간 이용. 연장 1번에 2시간, 예약 1건당 2번까지.
# 22시를 넘겨 끝나는 예약이나 연장은 할 수 없다. 이용이 끝난 시각부터 1시간이 지나야 다시 예약할 수 있다.
# 甲은 예약한 좌석을 매번 이용 시간이 끝날 때까지 이용했다(중간 반납 없음).
조건 = {"운영시간": True, "다시예약간격": True, "연장상한": True}

시작, 끝 = 9, 22


def 일정들():
    """甲의 하루 이용 일정: [(시작시각, 연장횟수), …]를 모두."""
    상한 = 2 if 조건["연장상한"] else 6
    간격 = 1 if 조건["다시예약간격"] else 0
    마감 = 끝 if 조건["운영시간"] else 40
    out = []

    def 채움(가능시각, 일정):
        if 일정:
            out.append(list(일정))
        for s in range(가능시각, 마감):
            for k in range(상한 + 1):
                e = s + 3 + 2 * k
                if e > 마감:
                    continue
                채움(e + 간격, 일정 + [(s, k)])

    채움(시작, [])
    return out


def 이용시간(일정):
    return sum(3 + 2 * k for _, k in 일정)


def 보기():
    A = 일정들()
    t10 = [a for a in A if 이용시간(a) == 10]
    t11 = [a for a in A if 이용시간(a) == 11]
    s13 = [a for a in A if a[0][0] == 13]
    ㄱ = bool(t10) and all(any(k == 0 for _, k in a) for a in t10)
    ㄴ = bool(t11) and all(a[0][0] == 9 for a in t11)
    ㄷ = bool(s13) and all(이용시간(a) <= 7 for a in s13)
    return {"ㄱ": ㄱ, "ㄴ": ㄴ, "ㄷ": ㄷ}


if __name__ == "__main__":
    print(보기())
    A = 일정들()
    print("10시간:", sorted({tuple(3 + 2 * k for _, k in a) for a in A if 이용시간(a) == 10}))
    print("11시간:", [a for a in A if 이용시간(a) == 11])
    print("13시 시작 최대:", max(이용시간(a) for a in A if a[0][0] == 13))
