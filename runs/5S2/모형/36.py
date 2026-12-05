"""36 현장 견학 장소 선정 — 지문의 기준을 그대로 옮김(v0.3: 조건 빼보기)."""
from itertools import combinations

조건 = {
    "인솔포함": True,    # 인원은 인솔 직원을 포함한 견학 인원 전체(36 + 4)
    "휴관": True,        # 견학일(둘째 수요일)에 운영
    "수용": True,        # 1회 수용 인원 ≥ 견학 인원
    "오전오후": True,    # 한 곳은 오전, 다른 한 곳은 오후에 견학할 수 있어야
    "단체면제": True,    # C: 40명 이상 단체는 관람료 면제
    "동점이동": True,    # 관람료 총액이 같으면 편도 이동 시간 합이 짧은 조합
}

견학일_수요일_차례 = 2  # 5월 둘째 수요일

# 이름: (편도 이동 시간(분), 1회 수용 인원, 휴관하는 수요일 차례, 1인 관람료, 수요일에 견학할 수 있는 때)
견학지 = {
    "A": (20, 38, (), 0, {"오전", "오후"}),         # 매주 월요일 휴관
    "B": (40, 50, (2, 4), 2000, {"오전", "오후"}),  # 매월 둘째ㆍ넷째 수요일 휴관
    "C": (30, 45, (), 1000, {"오전"}),              # 매주 일요일 휴관, 수요일 오전만, 40명 이상 단체 면제
    "D": (50, 60, (), 6000, {"오후"}),              # 매주 화요일 휴관, 단체 관람은 오후만
    "E": (35, 40, (), 0, {"오전"}),                 # 매주 월요일 휴관, 수요일 오전만
}

선지 = {"①": ("A", "D"), "②": ("B", "E"), "③": ("C", "D"), "④": ("C", "E"), "⑤": ("D", "E")}


def 인원():
    return 36 + 4 if 조건["인솔포함"] else 36


def 관람료(n):
    요금 = 견학지[n][3]
    if n == "C" and 조건["단체면제"] and 인원() >= 40:
        return 0
    return 요금 * 인원()


def 개별통과(n):
    _, 수용, 휴관, _, _ = 견학지[n]
    if 조건["수용"] and 수용 < 인원():
        return False
    if 조건["휴관"] and 견학일_수요일_차례 in 휴관:
        return False
    return True


def 짝통과(a, b):
    if not (개별통과(a) and 개별통과(b)):
        return False
    if 조건["오전오후"]:
        ta, tb = 견학지[a][4], 견학지[b][4]
        return ("오전" in ta and "오후" in tb) or ("오후" in ta and "오전" in tb)
    return True


def 고르기(짝들):
    ok = [p for p in 짝들 if 짝통과(*p)]
    if not ok:
        return None
    if 조건["동점이동"]:
        key = lambda p: (관람료(p[0]) + 관람료(p[1]), 견학지[p[0]][0] + 견학지[p[1]][0])
    else:
        key = lambda p: 관람료(p[0]) + 관람료(p[1])
    best = min(map(key, ok))
    win = sorted(p for p in ok if key(p) == best)
    return list(win[0]) if len(win) == 1 else [list(w) for w in win]


def 답():
    r = 고르기(list(combinations(견학지, 2)))   # 열 개의 짝 모두에서
    return r


def 오답값():
    """오답마다 조건 하나를 놓친 풀이를 선지 다섯 안에서 재현한다."""
    놓침 = {"①": "인솔포함", "②": "휴관", "④": "오전오후", "⑤": "단체면제"}
    out = {}
    for c, k in 놓침.items():
        조건[k] = False
        r = 고르기(list(선지.values()))
        조건[k] = True
        out[c] = ", ".join(r)
    return out


if __name__ == "__main__":
    for a, b in combinations(견학지, 2):
        print(a, b, 짝통과(a, b), 관람료(a) + 관람료(b), 견학지[a][0] + 견학지[b][0])
    print(답(), 오답값())
