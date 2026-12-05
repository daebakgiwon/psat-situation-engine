# 28번 모형 — 컵 a개, 접시 b개를 모두 따져 최대 월 수익
def 답():
    best = None
    for a in range(0, 25):
        for b in range(0, 25):
            if 3 * a + 1 * b > 24 or 1 * a + 2 * b > 20:
                continue
            n = a + b
            가마 = -(-n // 5)
            v = 20000 * a + 9000 * b - 10000 * 가마
            if best is None or v > best:
                best = v
    return best

def 오답값():
    return {"②": "컵 6ㆍ접시 6, 가마 2번(174,000 − 20,000)",
            "③": "컵 7ㆍ접시 3, 가마 1번(167,000 − 10,000)",
            "④": "컵 6ㆍ접시 6, 가마 1번(174,000 − 10,000)",
            "⑤": "가마 사용료를 빼지 않음(174,000)"}
