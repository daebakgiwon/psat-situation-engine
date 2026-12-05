# 11번 모형 — 서랍 자물쇠 비밀번호 맞히기
# 비밀번호: 1 ～ 6 가운데 서로 다른 숫자 3개를 늘어놓은 세 자리 수.
# 입력한 수(서로 다른 숫자 3개)에 대해 자물쇠는
#   맞음 = 숫자와 자리가 모두 같은 것의 개수, 있음 = 비밀번호에 있는 숫자이지만 자리가 다른 것의 개수
# 를 알려 준다.
from itertools import permutations, product

숫자 = "123456"
조건 = {"입력서로다름": True}


def 번호들():
    return ["".join(p) for p in permutations(숫자, 3)]


def 입력들():
    if 조건["입력서로다름"]:
        return ["".join(p) for p in permutations(숫자, 3)]
    return ["".join(p) for p in product(숫자, repeat=3)]


def 알림(번호, 입력):
    맞음 = sum(a == b for a, b in zip(번호, 입력))
    있음 = sum(1 for i, x in enumerate(입력) if x != 번호[i] and x in 번호)
    return (맞음, 있음)


def 보기():
    B = 번호들()
    # ㄱ. 어떤 수를 입력하여 '맞음 0, 있음 3'이면 비밀번호로 가능한 수는 하나뿐이다.
    ㄱ = all(len([b for b in B if 알림(b, x) == (0, 3)]) == 1
            for x in 입력들() if any(알림(b, x) == (0, 3) for b in B))
    # ㄴ. 123 → (1, 0), 145 → (1, 2)이면 비밀번호는 154이다.
    후보 = [b for b in B if 알림(b, "123") == (1, 0) and 알림(b, "145") == (1, 2)]
    ㄴ = bool(후보) and all(b == "154" for b in 후보)
    # ㄷ. 123 → (0, 1)이면 456을 입력할 때 '있음'은 1 이상이다.
    후보 = [b for b in B if 알림(b, "123") == (0, 1)]
    ㄷ = all(알림(b, "456")[1] >= 1 for b in 후보)
    # ㄹ. 자물쇠가 '맞음 2, 있음 1'을 알려 주는 일은 없다.
    ㄹ = not any(알림(b, x) == (2, 1) for b in B for x in 입력들())
    return {"ㄱ": ㄱ, "ㄴ": ㄴ, "ㄷ": ㄷ, "ㄹ": ㄹ}


if __name__ == "__main__":
    print(보기())
    B = 번호들()
    print("ㄱ 반례(123 → 0,3):", [b for b in B if 알림(b, "123") == (0, 3)])
    print("ㄷ 반례:", [b for b in B if 알림(b, "123") == (0, 1) and 알림(b, "456")[1] == 0])
