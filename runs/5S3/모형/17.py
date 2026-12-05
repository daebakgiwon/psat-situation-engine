# 17번 모형 — 겉조건(설립 1년 이상ㆍ회원 10명 이상) → 기본 점수(계획 0.6 + 참여 0.4) ± 가감점 → 동점이면 회원 많은 곳
조건 = {"설립": True, "회원": True, "가점": True, "감점": True, "동점": True}
기준일 = (2025, 3, 1)
현황 = {  # 설립일, 회원, 계획, 참여, 공동 신청, 최근 3년 지원
    "甲": ((2023, 5, 10), 14, 85, 80, True, False),
    "乙": ((2024, 4, 15), 18, 95, 90, False, False),
    "丙": ((2022, 9, 1), 9, 90, 95, True, False),
    "丁": ((2024, 2, 20), 12, 90, 85, False, True),
    "戊": ((2021, 7, 1), 20, 80, 90, False, False),
}


def 점수(v, 바꿈=False):
    _, _, 계획, 참여, 공동, 이력 = v
    w1, w2 = (0.4, 0.6) if 바꿈 else (0.6, 0.4)
    s = 계획 * w1 + 참여 * w2
    if 조건["가점"] and 공동:
        s += 2
    if 조건["감점"] and 이력:
        s -= 3
    return round(s, 6)


def 선정(바꿈=False):
    y, m, d = 기준일
    후보 = []
    for k, v in 현황.items():
        if 조건["설립"] and (v[0][0] + 1, v[0][1], v[0][2]) > (y, m, d):
            continue
        if 조건["회원"] and v[1] < 10:
            continue
        후보.append(k)
    최고 = max(점수(현황[k], 바꿈) for k in 후보)
    동 = [k for k in 후보 if 점수(현황[k], 바꿈) == 최고]
    if len(동) > 1:
        if not 조건["동점"]:
            return sorted(동)
        return max(동, key=lambda k: 현황[k][1])
    return 동[0]


def 답():
    return 선정()


def 오답값():
    out = {}
    for c, 끌 in (("②", "설립"), ("③", "회원"), ("④", "감점")):
        조건[끌] = False
        out[c] = 선정()
        조건[끌] = True
    out["⑤"] = 선정(바꿈=True)   # 두 점수의 가중치를 바꿔 적용
    return out


if __name__ == "__main__":
    print(답(), 오답값(), {k: 점수(v) for k, v in 현황.items()})
