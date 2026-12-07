"""37 학교 위탁급식업체 선정 — 평가표ㆍ감점ㆍ동점 규칙."""

업체 = {
    #      비율, 식재료비, 인건비, 위생, 행정처분
    "A": (74, 3400, 1300, "보통", 0),
    "B": (71, 3500, 1500, "보통", 0),
    "C": (62, 3300, 1400, "우수", 0),
    "D": (78, 3100, 1200, "우수", 2),
    "E": (58, 3600, 1500, "우수", 0),
}


def 품질(r):
    return 30 if r >= 70 else (20 if r >= 50 else 10)


def 단가(p):
    return 30 if p < 4500 else (25 if p < 5000 else 15)


위생점수 = {"우수": 40, "보통": 30, "미흡": 10}


def 점수(k):
    r, f, l, h, d = 업체[k]
    return 품질(r) + 단가(f + l) + 위생점수[h] - 10 * d


def 답():
    best = max(점수(k) for k in 업체)
    top = [k for k in 업체 if 점수(k) == best]
    if len(top) > 1:
        q = max(품질(업체[k][0]) for k in top)
        top = [k for k in top if 품질(업체[k][0]) == q]
    assert len(top) == 1, top
    return top[0]


def 오답값():
    return {
        "④ D": "행정처분 감점을 빠뜨리면 D가 100점으로 가장 높다",
        "③ C": "동점 규칙을 위생 관리 점수로 잘못 적용하면 C",
    }
