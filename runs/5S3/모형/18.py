# 18번 모형 — 합산 점수 차례(동점이면 면접), 1지망 → 2지망 → 남은 부서, 인사부는 노무 자격증, 홍보부는 면접 80점 이상
조건 = {"동점": True, "자격증": True, "면접기준": True, "2지망": True, "남은부서": True}
부서 = ["기획부", "총무부", "인사부", "홍보부", "회계부"]
직원 = {  # 필기, 면접, 1지망, 2지망, 노무 자격증
    "甲": (70, 80, "인사부", "기획부", False),
    "乙": (95, 75, "인사부", "기획부", False),
    "丙": (80, 85, "인사부", "홍보부", True),
    "丁": (85, 80, "인사부", "총무부", True),
    "戊": (85, 70, "홍보부", "회계부", False),
}


def 배치():
    차례 = sorted(직원, key=lambda p: (-(직원[p][0] + 직원[p][1]), -(직원[p][1] if 조건["동점"] else 직원[p][0])))
    남음 = {d: 1 for d in 부서}
    결과 = {}
    for p in 차례:
        필, 면, a, b, 자 = 직원[p]

        def 가능(d):
            if 남음[d] < 1:
                return False
            if 조건["자격증"] and d == "인사부" and not 자:
                return False
            if 조건["면접기준"] and d == "홍보부" and 면 < 80:
                return False
            return True
        if 가능(a):
            d = a
        elif 조건["2지망"] and 가능(b):
            d = b
        elif 조건["남은부서"]:
            남은 = [x for x in 부서 if 가능(x)]
            if len(남은) != 1:
                raise ValueError(f"{p}: 남은 부서가 하나로 정해지지 않음 {남은}")
            d = 남은[0]
        else:
            continue
        남음[d] -= 1
        결과[p] = d
    return 결과


def 답():
    return 배치().get("甲")


def 오답값():
    out = {}
    for c, 끌 in (("②", "자격증"), ("③", "동점"), ("⑤", "면접기준")):
        조건[끌] = False
        out[c] = 배치()["甲"]
        조건[끌] = True
    out["④"] = 직원["甲"][2]   # 차례ㆍ자격 요건을 보지 않고 1지망을 그대로 답함
    return out


if __name__ == "__main__":
    print(배치(), 오답값())
