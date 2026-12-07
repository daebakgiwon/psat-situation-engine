# 8번 모형 — 사무실 커피: 카페(1잔 1,500원) vs 커피 머신 대여(월 160,000원 + 1잔 500원, 원두ㆍ컵 값 월 상한 40,000원)
# 직원 1인당 근무일마다 1잔, 한 달 근무일 20일
조건 = {"원두값": True, "상한": True, "근무일": True}

일수 = 20


def 잔(p):
    return p * (일수 if 조건["근무일"] else 1)


def 카페(p):
    return 1500 * 잔(p)


def 머신(p, 상한=True):
    원두 = 500 * 잔(p) if 조건["원두값"] else 0
    if 상한 and 조건["상한"]:
        원두 = min(원두, 40000)
    return 160000 + 원두


def 답():
    return min(p for p in range(1, 1000) if 머신(p) < 카페(p))


def 오답값():
    return {
        "①": min(p for p in range(1, 100) if 160000 < 카페(p)),                    # 원두ㆍ컵 값을 빠뜨림 → 6
        "③": min(p for p in range(1, 100) if 머신(p, 상한=False) <= 카페(p)),       # 상한 무시 + 같을 때 포함 → 8
        "④": min(p for p in range(1, 100) if 머신(p, 상한=False) < 카페(p)),        # 상한(40,000원) 무시 → 9
        "⑤": min(p for p in range(1, 100) if 200000 < 20000 * p),                  # 상한 적용 200,000원을 1인당 차 20,000원으로 나눔(원두값 이중 계산) → 11
    }


if __name__ == "__main__":
    print(답(), 오답값())
    for c in 조건:
        조건[c] = False; print(c, 답()); 조건[c] = True
