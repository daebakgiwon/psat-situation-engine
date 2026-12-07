# 7번 모형 — B학교 도서 x권
def 모든해():
    return [x for x in range(0, 116) if 2 * x + x + (x + 15) == 115]

def 답():
    return 모든해()[0]

def 오답값():
    return {"②": "C학교 도서(40권)", "③": "A학교 도서(50권)", "④": "B + C(65권)", "⑤": "A + C(90권)"}
