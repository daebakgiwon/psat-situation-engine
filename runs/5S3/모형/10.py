# 10번 모형 — 구슬 교환소: 빨강 2개 → 파랑 1개, 파랑 3개 → 노랑 1개. 한 묶음을 바꾸는 것이 1번.
# 처음에 빨간 구슬만 가진 甲 ～ 丙이 더 바꿀 수 없을 때까지 바꿈. 세 사람이 처음 가진 빨간 구슬 수의 합은?
조건 = {"甲횟수": True, "甲세색": True, "乙같은수": True, "乙파랑없음": True, "丙차": True, "丙빨강없음": True}
상한 = 200


def 바꾼뒤(v):
    """처음 빨간 구슬 v개 → 더 바꿀 수 없을 때의 (빨강, 파랑, 노랑). 바꾸는 차례와 상관없이 하나로 정해진다."""
    파, 빨 = divmod(v, 2)
    노, 파 = divmod(파, 3)
    return (빨, 파, 노)


def 횟수(v):
    파 = v // 2               # 빨강 → 파랑을 바꾼 번수
    return 파 + 파 // 3        # 파랑 → 노랑을 바꾼 번수를 더함


def _해(丙거꾸로=False, 세색무시=False, 乙파랑무시=False, 丙빨강무시=False):
    r = []
    for 甲 in range(1, 상한):
        f甲 = 바꾼뒤(甲)
        if 조건["甲횟수"] and 횟수(甲) != 9:
            continue
        if 조건["甲세색"] and not 세색무시 and not all(f甲):
            continue
        for 乙 in range(1, 상한):
            f乙 = 바꾼뒤(乙)
            if 조건["乙같은수"] and sum(f乙) != sum(f甲):
                continue
            if 조건["乙파랑없음"] and not 乙파랑무시 and f乙[1] != 0:
                continue
            for 丙 in range(1, 상한):
                if 조건["丙차"] and 丙 != (乙 + 3 if 丙거꾸로 else 乙 - 3):
                    continue
                if 조건["丙빨강없음"] and not 丙빨강무시 and 바꾼뒤(丙)[0] != 0:
                    continue
                r.append((甲, 乙, 丙))
    return r


def 모든해():
    return [sum(t) for t in _해()]


def 답():
    s = {sum(t) for t in _해()}
    assert len(s) == 1
    return s.pop()


def 오답값():
    정답 = 답()
    def 다른(**k):
        s = sorted({sum(t) for t in _해(**k)} - {정답})
        return s[0] if len(s) == 1 else s
    return {
        "①": 다른(세색무시=True),     # '세 가지 색 모두'를 놓쳐 甲을 14개로 봄 → 乙 13, 丙 10 → 37
        "②": 다른(乙파랑무시=True)[1],  # '乙은 파란 구슬이 없다'를 놓쳐 乙 15(파랑 1) → 丙 12 → 42 (다른 해 34도 나옴)
        "④": 다른(丙거꾸로=True),     # '乙보다 3개 적었다'를 3개 많다로 읽음 → 丙 22 → 56
        "⑤": 다른(丙빨강무시=True),   # '丙은 빨간 구슬이 없었다'를 놓쳐 乙 24, 丙 21 → 60
    }


if __name__ == "__main__":
    print(_해(), 답(), 오답값())
