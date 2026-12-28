# 10번 모형 — 무게 구간 스티커: 3 kg 이하 초록, 3 초과 6 이하 노랑, 6 초과 10 이하 빨강, 10 초과 파랑
# A, B 초록 / C 노랑 / D, E 빨강, 무게는 kg 단위 자연수. A＋C, A＋D가 모두 빨강 구간.
# 다섯 상자 무게 합의 최댓값과 최솟값의 차는?
import itertools

조건 = {"AC빨강": True, "AD빨강": True}


def 색(w, 읽기="바름"):
    if 읽기 == "바름":      # 이하/초과
        return "초록" if w <= 3 else "노랑" if w <= 6 else "빨강" if w <= 10 else "파랑"
    if 읽기 == "이상미만":  # 초과를 이상으로, 이하를 미만으로 읽음
        return "초록" if w < 3 else "노랑" if w < 6 else "빨강" if w < 10 else "파랑"
    if 읽기 == "미만초과":  # 이하를 미만으로만 읽음(경계값은 어느 색도 아님)
        if w in (3, 6, 10):
            return "없음"
        return "초록" if w < 3 else "노랑" if w < 6 else "빨강" if w < 10 else "파랑"


def 합들(읽기="바름", ac=True, ad=True):
    s = set()
    for A, B, C, D, E in itertools.product(range(1, 16), repeat=5):
        if [색(x, 읽기) for x in (A, B, C, D, E)] != ["초록", "초록", "노랑", "빨강", "빨강"]:
            continue
        if ac and 조건["AC빨강"] and 색(A + C, 읽기) != "빨강":
            continue
        if ad and 조건["AD빨강"] and 색(A + D, 읽기) != "빨강":
            continue
        s.add(A + B + C + D + E)
    return s


def 차(**kw):
    s = 합들(**kw)
    return max(s) - min(s)


def 답():
    return 차()


def 오답값():
    return {
        "①": 차(읽기="미만초과"),   # '이하'를 '미만'으로 읽음 → 25 − 22 = 3
        "②": 차(읽기="이상미만"),   # '초과'를 '이상'으로, '이하'를 '미만'으로 읽음 → 25 − 19 = 6
        "④": 차(ac=False),          # A＋C가 빨강이라는 정보를 쓰지 않음 → 29 − 20 = 9
        "⑤": 차(ad=False),          # A＋D가 빨강(10 kg 이하)이라는 정보를 쓰지 않음 → 32 − 22 = 10
    }


if __name__ == "__main__":
    print(min(합들()), max(합들()), 답(), 오답값())
