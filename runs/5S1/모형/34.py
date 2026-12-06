# 34번 모형 — <상황>: B 반대 2명 이상, D 기권 없음. 분과 표결(찬성ㆍ반대ㆍ기권), 동의 분과 3개 이상ㆍ위원 수 합 15명 이상이면 가결
from itertools import combinations
분과 = {"A": 3, "B": 5, "C": 5, "D": 7, "E": 9}

def 표(k):
    n = 분과[k]
    for 찬 in range(n + 1):
        for 반 in range(n + 1 - 찬):
            기 = n - 찬 - 반
            if k == "B" and 반 < 2:      # <상황> B분과는 반대 2명 이상
                continue
            if k == "D" and 기 != 0:     # <상황> D분과는 기권 없음
                continue
            yield 찬, 반, 기

def 동의최소(k):
    n = 분과[k]
    v = [찬 for 찬, 반, 기 in 표(k) if 기 * 2 < n and 찬 > 반]
    return min(v) if v else None

def 답():
    best = None
    for r in range(3, 6):
        for 묶음 in combinations(분과, r):
            if sum(분과[k] for k in 묶음) < 15:
                continue
            m = [동의최소(k) for k in 묶음]
            if None in m:
                continue
            t = sum(m)   # 동의하지 않은 분과는 찬성 0으로 둘 수 있다
            best = t if best is None else min(best, t)
    return best

def 오답값():
    return {"①": "계산 실수 값",
            "②": "위원 수 합 15명 요건과 B분과 조건을 놓치고 A, B, C(2+2+2)를 고른 값",
            "④": "위원 수 합이 15명에 딱 맞는 A, C, D(2+2+4)를 고른 값",
            "⑤": "기권을 쓰지 않고 과반수 찬성만으로 셈한 값(A 2, C 3, D 4)"}
