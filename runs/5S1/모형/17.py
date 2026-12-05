# 17번 모형 — 겉조건(나이ㆍ창업 후 기간ㆍ체납)으로 거르고 점수 합, 동점이면 상시 고용 인원
기업 = {
    "A": dict(나이=34, 기간=5, 체납=0, 계획="상", 인원=3, 연계=True),
    "B": dict(나이=42, 기간=2, 체납=0, 계획="상", 인원=6, 연계=True),
    "C": dict(나이=31, 기간=8, 체납=0, 계획="상", 인원=5, 연계=True),
    "D": dict(나이=28, 기간=1, 체납=80, 계획="상", 인원=4, 연계=True),
    "E": dict(나이=39, 기간=6, 체납=0, 계획="중", 인원=6, 연계=True),
}


def 겉(c):
    return c["나이"] <= 39 and c["기간"] < 7 and c["체납"] == 0


def 점수(c):
    p = {"상": 40, "중": 30, "하": 20}[c["계획"]]
    p += 30 if c["인원"] >= 5 else (20 if c["인원"] >= 3 else 10)
    p += 20 if c["연계"] else 0
    return p


def 답():
    대상 = [k for k, c in 기업.items() if 겉(c)]
    best = max(점수(기업[k]) for k in 대상)
    top = sorted([k for k in 대상 if 점수(기업[k]) == best], key=lambda k: -기업[k]["인원"])
    assert len(top) == 1 or 기업[top[0]]["인원"] != 기업[top[1]]["인원"]
    return top[0]


if __name__ == "__main__":
    print({k: (겉(c), 점수(c)) for k, c in 기업.items()}, 답())
