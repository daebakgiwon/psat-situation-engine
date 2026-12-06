# 31번 모형 — 전시실 A ～ F(한 줄), 로비는 A, C, D, F와 이어짐. 전시실을 한 번씩 관람하는 동선(관람 차례)의 수
from itertools import permutations

방 = "ABCDEF"
문 = {("A", "B"), ("B", "C"), ("C", "D"), ("D", "E"), ("E", "F")}   # 이웃한 두 전시실 사이에만 문
로비방 = set("ACDF")                                                 # 로비와 문으로 이어진 전시실

조건 = {
    "로비로_돌아옴": True,   # 규칙 1: 관람을 마치면 로비로 돌아온다(마지막 전시실이 로비와 이어져야)
    "로비_경유": True,       # 규칙 2: 로비는 몇 번이든 지날 수 있다
}


def 이동가능(x, y):
    if (x, y) in 문 or (y, x) in 문:
        return True
    if 조건["로비_경유"] and x in 로비방 and y in 로비방:
        return True
    return False


def 동선들():
    out = []
    for p in permutations(방):                 # 한 번 들어간 전시실에는 다시 들어가지 않음 → 순열
        if p[0] not in 로비방:                 # 규칙 1: 로비에서 출발
            continue
        if 조건["로비로_돌아옴"] and p[-1] not in 로비방:
            continue
        if all(이동가능(x, y) for x, y in zip(p, p[1:])):
            out.append("".join(p))
    return out


def 답():
    return len(동선들())


def 오답값():
    d = 동선들()
    return {
        "①": "로비를 지나 다른 전시실로 갈 수 있다는 규칙(규칙 2)을 놓쳐 ABCDEF, FEDCBA만 센 값(2)",
        "②": len({min(s, s[::-1]) for s in d}),   # 거꾸로 도는 동선을 같은 동선으로 본 값(4)
        "③": sum(1 for s in d if any((x, y) not in 문 and (y, x) not in 문 for x, y in zip(s, s[1:]))),  # '로비를 지날 수 있다'를 '지나야 한다'로 읽어 로비를 거치는 동선만 센 값(6)
        "⑤": "마지막 전시실이 로비와 이어져 있어야 한다는 점(규칙 1)을 놓쳐 B, E실에서 끝나는 차례까지 센 값(24)",
    }


if __name__ == "__main__":
    print(답(), 동선들(), 오답값())
    for c in 조건:
        조건[c] = False; print(c, 답()); 조건[c] = True
