# 35번 모형 — 금화 A ～ H 중 가짜 1개(무겁거나 가벼움), 양팔저울 세 번의 결과에서 가짜와 무게를 찾는다
금화 = "ABCDEFGH"
# (왼쪽, 오른쪽, 결과) — 결과: "왼" 왼쪽이 무겁다, "오" 오른쪽이 무겁다, "평" 평형
저울 = {
    "첫째": ("BEH", "ACG", "오"),   # A, C, G 쪽이 무겁다
    "둘째": ("BFG", "ACH", "왼"),   # B, F, G 쪽이 무겁다
    "셋째": ("BCD", "AFH", "왼"),   # B, C, D 쪽이 무겁다
}
조건 = {"첫째": True, "둘째": True, "셋째": True}


def 결과(가짜, 무게, 왼, 오):
    d = 1 if 무게 == "무겁다" else -1
    w = (d if 가짜 in 왼 else 0) - (d if 가짜 in 오 else 0)
    return "왼" if w > 0 else ("오" if w < 0 else "평")


def 모든해():
    out = []
    for c in 금화:
        for m in ("무겁다", "가볍다"):
            if all(결과(c, m, l, r) == res for k, (l, r, res) in 저울.items() if 조건[k]):
                out.append([c, m])
    return out


def 답():
    s = 모든해()
    return s[0] if len(s) == 1 else s


def 오답값():
    return {
        "①": "첫째 결과를 놓친 값 — A가 가벼우면 둘째ㆍ셋째는 맞지만 첫째에서 B, E, H 쪽이 무거워야 한다",
        "②": "첫째 결과를 놓친 값 — B가 무거우면 둘째ㆍ셋째는 맞지만 첫째에서 B, E, H 쪽이 무거워야 한다",
        "③": "둘째 결과를 놓친 값 — C가 무거우면 첫째ㆍ셋째는 맞지만 둘째에서 A, C, H 쪽이 무거워야 한다",
        "④": "셋째 결과를 놓친 값 — G는 셋째에서 저울에 오르지 않아 G가 가짜라면 셋째는 평형이어야 한다",
    }


if __name__ == "__main__":
    print(모든해())
    for c in 조건:
        조건[c] = False; print(c, 모든해()); 조건[c] = True
