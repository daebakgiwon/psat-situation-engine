# 13번 모형 — 계주 구간 기록과 순위가 바뀐 지점
# 甲ㆍ乙ㆍ丙 3팀, 4구간. 구간 기록은 모두 11초, 12초, 13초 가운데 하나(같은 구간에서 같아도 된다).
# 1구간 기록: 甲 11, 乙 12, 丙 13. 각 구간 끝 지점에서 기록 합이 작은 팀부터 순위. 어느 지점에서도 기록 합이 같은 팀은 없음.
# 2구간 끝, 3구간 끝, 결승선에서 모두 순위가 바뀌었다(바로 앞 지점과 달라진 팀이 있음).
from itertools import product

팀 = "甲乙丙"
조건 = {"기록 11 ～ 13초": True, "동점 없음": True, "세 지점 모두 바뀜": True}


def 경우들():
    값 = [11, 12, 13] if 조건["기록 11 ～ 13초"] else [10, 11, 12, 13, 14]
    구간후보 = list(product(값, repeat=3))
    out = []
    for a, b, c in product(구간후보, repeat=3):
        legs = [(11, 12, 13), a, b, c]
        cum = [0, 0, 0]
        순위들 = []
        ok = True
        for L in legs:
            cum = [cum[i] + L[i] for i in range(3)]
            if 조건["동점 없음"] and len(set(cum)) < 3:
                ok = False
                break
            순위들.append(tuple(sorted(range(3), key=lambda i: (cum[i], i))))
        if not ok:
            continue
        바뀜 = [순위들[k] != 순위들[k - 1] for k in range(1, 4)]
        if 조건["세 지점 모두 바뀜"] and not all(바뀜):
            continue
        out.append((legs, 순위들))
    return out


def 보기():
    E = 경우들()
    ㄱ = all(o[3] != o[0] for legs, o in E)
    ㄴ = all(o[3][0] == 2 for legs, o in E if legs[1][2] == 11)          # 丙 2구간 11초 → 丙 결승 1위
    ㄷ = all(legs[2][2] == 11 for legs, o in E if o[3][2] == 0)           # 甲 결승 3위 → 丙 3구간 11초
    return {"ㄱ": ㄱ, "ㄴ": ㄴ, "ㄷ": ㄷ}


if __name__ == "__main__":
    for legs, o in 경우들():
        print(legs[1:], ["".join(팀[i] for i in x) for x in o])
    print(보기())
    for c in 조건:
        조건[c] = False
        print(c, "끔 →", 보기(), len(경우들()))
        조건[c] = True
