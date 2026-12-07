# 34번 모형 — 나눔 물품을 상자에 담을 때 필요한 상자의 최소 수
from itertools import product
from functools import lru_cache
무게 = {"쌀": 7, "김치": 3, "생수": 5, "라면": 1, "세제": 4}     # kg, <상황> 표
수량 = {"쌀": 3, "김치": 4, "생수": 2, "라면": 5, "세제": 3}
이름 = list(무게)

def 담을수있다(d):
    if sum(무게[k] * d[k] for k in 이름) > 10:                    # 규칙: 10 kg 이하
        return False
    if sum(1 for k in 이름 if d[k]) > 2:                          # 규칙: 두 종류 이하
        return False
    if d["세제"] and (d["쌀"] or d["김치"]):                      # 규칙: 세제는 쌀ㆍ김치와 따로
        return False
    return True

def 최소(규칙=담을수있다):
    꼴 = [c for c in product(*[range(수량[k] + 1) for k in 이름])
         if sum(c) and 규칙(dict(zip(이름, c)))]
    @lru_cache(None)
    def f(남):
        if sum(남) == 0:
            return 0
        i = next(j for j, x in enumerate(남) if x)
        best = 99
        for c in 꼴:
            if c[i] and all(c[j] <= 남[j] for j in range(len(이름))):
                best = min(best, 1 + f(tuple(남[j] - c[j] for j in range(len(이름)))))
        return best
    return f(tuple(수량[k] for k in 이름))

def 답():
    return 최소()

def 오답값():
    return {"①": "총무게 60 kg에 못 미쳐 담을 수 없는 값(쌀 3포대에 상자 하나를 더한 셈 실수)",
            "②": "총무게 60 kg에 못 미쳐 담을 수 없는 값(종류ㆍ무게 규칙을 함께 놓친 셈)",
            "③": "총무게 60 kg을 10 kg으로 나누기만 한 값 — 모든 상자를 꼭 10 kg으로 채울 수 있는지 따지지 않음",
            "⑤": "쌀 상자에 라면을 먼저 넣어 김치가 남는 경우처럼 덜 채운 담기 방법의 값"}
