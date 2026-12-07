# 28번 모형 — 생일 맞히기 놀이.
# 네 단계: ① 태어난 달 × 4  ② + 9  ③ × 25  ④ + 태어난 날.  바르게 하면 100 × 달 + 날 + 225.
# 甲은 두 번 계산했고 두 번 모두 네 단계 가운데 꼭 한 단계를 빠뜨렸다(그 밖의 계산은 맞음). 결과는 376, 526.
# 생일(달 1 ～ 12, 날 1 ～ 31) 가운데 두 결과를 모두 낼 수 있는 것을 모두 찾는다.
조건 = {"첫 결과 376": True, "둘째 결과 526": True, "꼭 한 단계만 빠뜨림": True}
결과 = [376, 526]
날짜들 = [(m, d) for m in range(1, 13) for d in range(1, 32)]


def 계산(m, d, 뺀단계):
    v = m
    단계 = [lambda x: x * 4, lambda x: x + 9, lambda x: x * 25, lambda x: x + d]
    for i, f in enumerate(단계):
        if i not in 뺀단계:
            v = f(v)
    return v


def 빼는법():
    if 조건["꼭 한 단계만 빠뜨림"]:
        return [(i,) for i in range(4)]
    # 끄면: 빠뜨렸다는 말이 없으므로 두 결과를 바르게 계산한 값으로 읽음
    return [()]


def 후보(R):
    return {(m, d) for (m, d) in 날짜들 for s in 빼는법() if 계산(m, d, s) == R}


def 모든해():
    쓸 = [R for R, c in zip(결과, ["첫 결과 376", "둘째 결과 526"]) if 조건[c]]
    s = set(날짜들)
    for R in 쓸:
        s &= 후보(R)
    return [[m, d] for (m, d) in sorted(s)]


def 답():
    h = 모든해()
    return h[0] if len(h) == 1 else h


def 오답값():
    def 읽기(R):
        m, d = divmod(R - 225, 100)
        return [m, d]
    첫 = sorted(후보(376))
    둘 = sorted(후보(526))
    return {"①": 읽기(526),                                  # 둘째 결과를 바르게 계산한 것으로 보고 225를 빼 읽음 → 3월 1일
            "③": [list(x) for x in 첫 if list(x) != 답()][0],   # 첫 결과(376)만 보고 ①을 빠뜨린 경우의 다른 해 → 6월 1일
            "④": [list(x) for x in 둘 if list(x) != 답()][0],   # 둘째 결과(526)만 보고 ①을 빠뜨린 경우 → 11월 26일
            "⑤": [list(x) for x in 둘 if list(x) != 답()][1]}   # 둘째 결과만 보고 ①을 빠뜨린 경우의 다른 해 → 12월 1일


if __name__ == "__main__":
    print(모든해(), 답(), 오답값())
    print(sorted(후보(376)), sorted(후보(526)))
    for c in 조건:
        조건[c] = False
        print(c, "끔 →", 모든해()[:8])
        조건[c] = True
