# 32번 모형 — 운동장 깃대 1 ～ 30번, 학생 1번부터 n번까지 차례로 운동장을 돎(n은 알 수 없음)
# 홀수 번호 학생: 자기 번호의 배수인 깃대 가운데 내려진 깃발을 올린다(올려진 것은 그대로)
# 짝수 번호 학생: 자기 번호의 배수인 깃대 가운데 올려진 깃발을 내린다(내려진 것은 그대로)
N = 30

조건 = {
    "홀수는_올리기만": True,  # 끄면: 홀수 번호 학생도 상태를 바꾼다(올려진 것은 내림)
    "짝수는_내리기만": True,  # 끄면: 짝수 번호 학생도 상태를 바꾼다(내려진 것은 올림)
    "18번_올라감": True,      # <상황>
    "30번_내려감": True,      # <상황>
}


def 상태(n):
    올림 = [False] * (N + 1)                  # 처음에는 모두 내려져 있음
    for k in range(1, n + 1):
        for j in range(k, N + 1, k):
            if k % 2 == 1:
                올림[j] = True if 조건["홀수는_올리기만"] else (not 올림[j])
            else:
                올림[j] = False if 조건["짝수는_내리기만"] else (not 올림[j])
    return 올림


def 가능한n():
    out = []
    for n in range(1, N + 1):
        s = 상태(n)
        if 조건["18번_올라감"] and not s[18]:
            continue
        if 조건["30번_내려감"] and s[30]:
            continue
        out.append(n)
    return out


def 보기():
    P = 가능한n()
    S = {n: 상태(n) for n in P}
    # ㄱ. 운동장을 돈 학생은 9명 이상이다.
    ㄱ = bool(P) and all(n >= 9 for n in P)
    # ㄴ. 28번 깃발이 내려져 있다면, 14번 깃발도 내려져 있다.
    ㄴ = all(not S[n][14] for n in P if not S[n][28])
    # ㄷ. 22번 깃발이 올려져 있다면, 26번 깃발도 올려져 있다.
    ㄷ = all(S[n][26] for n in P if S[n][22])
    return {"ㄱ": ㄱ, "ㄴ": ㄴ, "ㄷ": ㄷ}


if __name__ == "__main__":
    print(가능한n(), 보기())
    for c in 조건:
        조건[c] = False; print(c, 가능한n(), 보기()); 조건[c] = True
