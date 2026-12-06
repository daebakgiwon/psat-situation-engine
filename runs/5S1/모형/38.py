"""38 공모전 수상작 선정(겉속판)."""

심사 = {  # 甲 乙 丙 丁 戊
    "A": [85, 95, 82, 88, 76],
    "B": [90, 79, 86, 79, 92],
    "C": [92, 90, 94, 85, 88],
    "D": [80, 91, 84, 72, 82],
    "E": [89, 93, 88, 90, 86],
}
현장 = {"A": 88, "B": 93, "C": 95, "D": 90, "E": 91}
거주 = {"A": True, "B": True, "C": True, "D": True, "E": False}
표절 = {"A": False, "B": False, "C": True, "D": False, "E": False}
청년 = {"A": False, "B": False, "C": False, "D": True, "E": True}


def 서류(k):
    s = sorted(심사[k])[1:-1]  # 최고점ㆍ최저점 하나씩 제외
    return sum(s) / 3 + (3 if 청년[k] else 0)


def 답():
    후보 = [k for k in 심사 if 거주[k] and not 표절[k]]
    best = max(서류(k) for k in 후보)
    top = [k for k in 후보 if abs(서류(k) - best) < 1e-9]
    if len(top) > 1:
        m = max(현장[k] for k in top)
        top = [k for k in top if 현장[k] == m]
    assert len(top) == 1, top
    return top[0]
