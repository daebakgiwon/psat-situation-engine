# 8번 모형 — 월 정기권(120,000원 + 주차일마다 2,000원, 추가 요금 상한 20,000원) vs 일일권(8,000원)
조건 = {"추가요금": True, "상한": True}


def 정기권(d, 상한=True):
    추가 = 2000 * d if 조건["추가요금"] else 0
    if 상한 and 조건["상한"]:
        추가 = min(추가, 20000)
    return 120000 + 추가


def 답():
    return min(d for d in range(1, 32) if 정기권(d) < 8000 * d)


def 오답값():
    return {
        "①": min(d for d in range(1, 32) if 120000 < 8000 * d),                       # 추가 요금을 빠뜨림 → 16
        "③": min(d for d in range(1, 32) if 정기권(d, 상한=False) <= 8000 * d),        # 상한 무시 + 같을 때도 포함 → 20
        "④": min(d for d in range(1, 32) if 정기권(d, 상한=False) < 8000 * d),         # 상한 무시 → 21
        "⑤": min(d for d in range(1, 32) if 140000 < 6000 * d),                       # 상한 140,000원을 하루 차 6,000원으로 나눔 → 24
    }
