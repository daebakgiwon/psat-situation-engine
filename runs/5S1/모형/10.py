# 10번 모형 — 헬스장 이용권 6월 구매
이용권 = {"1일권": (1, 10000), "3일권": (3, 27000), "5일권": (5, 40000), "7일권": (7, 49000), "10일권": (10, 60000)}
조정 = [("10일권", 1, 10, -20), ("7일권", 21, 30, -40)]   # (종류, 구매 시작일, 끝일, 증감 %)


def 가격(k, d):
    p = 이용권[k][1]
    for kk, a, b, r in 조정:
        if kk == k and a <= d <= b:
            p = p * (100 + r) // 100
    return p


def 구매():
    d, prev, out = 1, None, []
    while d <= 30:
        c = sorted((가격(k, d) / n, k) for k, (n, _) in 이용권.items() if k != prev and d + n - 1 <= 30)
        assert len(c) == 1 or c[0][0] < c[1][0], "1일당 가격 동점"
        k = c[0][1]
        out.append((d, k, 가격(k, d)))
        prev = k
        d += 이용권[k][0]
    return out


def 보기():
    b = 구매()
    할인 = any(p < 이용권[k][1] for _, k, p in b)
    return {
        "ㄱ": not 할인,
        "ㄴ": sum(1 for _, k, _p in b if k == "10일권") == 1,
        "ㄷ": b[-1][1] == "3일권",
        "ㄹ": sum(p for _, _k, p in b) == 184000,
    }


if __name__ == "__main__":
    print(구매(), 보기())
