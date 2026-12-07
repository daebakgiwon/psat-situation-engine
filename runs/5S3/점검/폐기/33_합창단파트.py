# 33번 모형 — 합창단 단원 甲 ～ 戊를 소프라노(S)ㆍ알토(A)ㆍ테너(T)에 배정
from itertools import product

파트음역 = {"S": (9, 14), "A": (6, 11), "T": (3, 8)}
인원 = {"S": 2, "A": 2, "T": 1}
단원 = ["甲", "乙", "丙", "丁", "戊"]
음역 = {"甲": (9, 15), "乙": (4, 14), "丙": (1, 14), "丁": (5, 14), "戊": (6, 15)}
경력 = {"甲": 4, "乙": 2, "丙": 5, "丁": 8, "戊": 12}

조건 = {
    "음역": True,      # 기준 1: 파트 음역 전체를 낼 수 있어야
    "인원": True,      # 기준 2: S 2, A 2, T 1
    "甲乙": True,      # 기준 3: 甲과 乙은 다른 파트
    "결과": True,      # <상황>: 알토 경력 합 > 소프라노 경력 합
}


def 합(배정, p):
    return sum(경력[d] for d in 단원 if 배정[d] == p)


def 배정들(최고음만=False):
    out = []
    for ps in product("SAT", repeat=5):
        b = dict(zip(단원, ps))
        ok = True
        for d in 단원:
            lo, hi = 음역[d]
            plo, phi = 파트음역[b[d]]
            if 최고음만:
                if hi < phi:
                    ok = False
            elif 조건["음역"] and not (lo <= plo and hi >= phi):
                ok = False
        if not ok:
            continue
        if 조건["인원"] and any(ps.count(p) != 인원[p] for p in "SAT"):
            continue
        if not 조건["인원"] and any(ps.count(p) == 0 for p in "SAT"):
            continue
        if 조건["甲乙"] and b["甲"] == b["乙"]:
            continue
        if 조건["결과"] and not (합(b, "A") > 합(b, "S")):
            continue
        out.append(b)
    return out


def 모든해():
    return sorted({합(b, "S") for b in 배정들()})


def 답():
    v = 모든해()
    return v[0] if len(v) == 1 else v


def 오답값():
    정답값 = 답()

    def 새값(키):
        조건[키] = False
        v = sorted({합(b, "S") for b in 배정들()} - {정답값})
        조건[키] = True
        return v[0]
    b = 배정들()[0]
    return {
        "①": 새값("甲乙"),                       # 甲과 乙을 다른 파트에 둔다는 기준을 놓쳐 乙을 소프라노에 넣은 값(6)
        "②": "음역을 최고음만 보고 丙도 소프라노에 넣을 수 있다고 보아 甲과 丙을 소프라노로 둔 값(9)",
        "④": 합(b, "A"),                          # 소프라노가 아닌 알토 두 단원의 경력 합(14)
        "⑤": 새값("결과"),                        # <상황>의 경력 비교를 놓치거나 거꾸로 읽어 戊를 소프라노에 넣은 값(16)
    }


if __name__ == "__main__":
    print(배정들(), 답(), 오답값())
    print("최고음만", sorted({합(b, "S") for b in 배정들(최고음만=True)}))
    for c in 조건:
        조건[c] = False; print(c, 모든해()); 조건[c] = True
