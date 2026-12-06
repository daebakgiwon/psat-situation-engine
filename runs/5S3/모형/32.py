# 32번 모형 — 사물함 1 ～ 30번, 학생 1번부터 n번까지 차례로 지나감(n은 알 수 없음)
# 홀수 번호 학생: 자기 번호의 배수인 사물함 가운데 닫힌 것을 연다(열린 것은 그대로)
# 짝수 번호 학생: 자기 번호의 배수인 사물함 가운데 열린 것을 닫는다(닫힌 것은 그대로)
N = 30

조건 = {
    "홀수는_열기만": True,    # 끄면: 홀수 번호 학생도 상태를 바꾼다(열린 것은 닫음)
    "짝수는_닫기만": True,    # 끄면: 짝수 번호 학생도 상태를 바꾼다(닫힌 것은 엶)
    "18번_열림": True,        # <상황>
    "30번_닫힘": True,        # <상황>
}


def 상태(n):
    열림 = [False] * (N + 1)                  # 처음에는 모두 닫힘
    for k in range(1, n + 1):
        for j in range(k, N + 1, k):
            if k % 2 == 1:
                열림[j] = True if 조건["홀수는_열기만"] else (not 열림[j])
            else:
                열림[j] = False if 조건["짝수는_닫기만"] else (not 열림[j])
    return 열림


def 가능한n():
    out = []
    for n in range(1, N + 1):
        s = 상태(n)
        if 조건["18번_열림"] and not s[18]:
            continue
        if 조건["30번_닫힘"] and s[30]:
            continue
        out.append(n)
    return out


def 보기():
    P = 가능한n()
    S = {n: 상태(n) for n in P}
    # ㄱ. 지나간 학생은 9명 이상이다.
    ㄱ = bool(P) and all(n >= 9 for n in P)
    # ㄴ. 28번 사물함이 닫혀 있다면, 14번 사물함도 닫혀 있다.
    ㄴ = all(not S[n][14] for n in P if not S[n][28])
    # ㄷ. 22번 사물함이 열려 있다면, 26번 사물함도 열려 있다.
    ㄷ = all(S[n][26] for n in P if S[n][22])
    return {"ㄱ": ㄱ, "ㄴ": ㄴ, "ㄷ": ㄷ}


if __name__ == "__main__":
    print(가능한n(), 보기())
    for c in 조건:
        조건[c] = False; print(c, 가능한n(), 보기()); 조건[c] = True
