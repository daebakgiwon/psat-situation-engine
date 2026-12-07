# 12번 모형 — 시내버스 노선 번호 체계
# 노선 번호 세 자리: 첫째 = 출발 권역, 둘째 = 도착 권역, 셋째 = 같은 출발ㆍ도착 권역 노선의 일련번호.
# 노선은 출발 권역 → 도착 권역 한 방향, 중간 정차 없음. 운행일(매일/평일)은 표.
# 甲: 토요일, 1권역 집 → 4권역 도서관 들름 → 집. 버스로만 이동, 서로 다른 노선 5개를 한 번씩.
표 = {
    "121": "매일", "131": "매일", "141": "평일",
    "211": "매일", "231": "매일", "241": "매일", "242": "평일",
    "311": "매일", "321": "매일", "341": "매일", "411": "평일",
    "412": "매일", "421": "매일", "431": "매일",
}
토요일 = [r for r, d in 표.items() if d == "매일"]


def 출발(r):
    return int(r[0])


def 도착(r):
    return int(r[1])


def 길(현재, 남은, 탄):
    if 남은 == 0:
        return [()] if 현재 == 1 else []
    out = []
    for r in 토요일:
        if r in 탄 or 출발(r) != 현재:
            continue
        for p in 길(도착(r), 남은 - 1, 탄 + (r,)):
            out.append((r,) + p)
    return out


def 모든경우():
    return [w for w in 길(1, 5, ()) if any(도착(r) == 4 for r in w)]


def 보기():
    W = 모든경우()
    assert W
    def 탄횟수_출발(w, k):
        return sum(출발(r) == k for r in w)
    def 도착횟수(w, k):
        return sum(도착(r) == k for r in w)
    # ㄱ. 412번을 탔다면 1권역에서 버스를 두 번 탔다
    ㄱ = all(탄횟수_출발(w, 1) == 2 for w in W if "412" in w)
    # ㄴ. 3권역에서 출발하는 노선을 탔다
    ㄴ = all(탄횟수_출발(w, 3) >= 1 for w in W)
    # ㄷ. 311번을 탔다면 4권역에 도착한 것은 한 번뿐
    ㄷ = all(도착횟수(w, 4) == 1 for w in W if "311" in w)
    assert any("311" in w for w in W) and any("412" in w for w in W)
    return {"ㄱ": ㄱ, "ㄴ": ㄴ, "ㄷ": ㄷ}


if __name__ == "__main__":
    for w in 모든경우():
        print(w)
    print(보기())
