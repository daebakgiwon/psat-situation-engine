# 33번 모형 — 기본 물감(빨강ㆍ노랑ㆍ파랑ㆍ흰색)은 넉넉하고 통이 필요 없다.
# 두 색을 섞어 만든 색은 빈 통 하나에 담아야 하고, 통에 담긴 색만 다시 섞는 데 쓸 수 있다(몇 번이든 덜어 씀).
# 한 번 담은 통은 비울 수 없다. 빈 통은 4개. 섞기표에 없는 두 색은 섞지 않는다.
# 묻는 것: 섞기표의 나오는 색 하나를 골라 빈 통 4개만으로 그 색을 만들 때, 고를 수 있는 색의 가짓수(색마다 따로).
from itertools import combinations

기본 = {"빨강", "노랑", "파랑", "흰색"}
섞기표 = {
    frozenset({"빨강", "노랑"}): "주황",
    frozenset({"노랑", "파랑"}): "초록",
    frozenset({"빨강", "파랑"}): "보라",
    frozenset({"파랑", "흰색"}): "하늘",
    frozenset({"주황", "보라"}): "갈색",
    frozenset({"초록", "하늘"}): "청록",
    frozenset({"보라", "하늘"}): "남색",
    frozenset({"갈색", "주황"}): "고동",
    frozenset({"갈색", "흰색"}): "베이지",
    frozenset({"청록", "초록"}): "녹청",
    frozenset({"남색", "보라"}): "진보라",
    frozenset({"남색", "청록"}): "감청",
    frozenset({"고동", "흰색"}): "밤색",
    frozenset({"갈색", "청록"}): "올리브",
}

조건 = {
    "통4개": True,        # 끄면: 통의 수에 제한이 없다
    "덜어쓰기": True,     # 끄면: 통에 담긴 색은 한 번 섞는 데 쓰면 없어진다(되풀이해 쓰지 못함)
    "통필요": True,       # 끄면: 섞어 만든 색을 통에 담지 않고 바로 쓸 수 있다(통 제한이 의미 없음)
}
통수 = 4


def 비용():
    """색마다 만드는 데 드는 통의 최소 수."""
    색들 = set(섞기표.values())
    if not 조건["통필요"]:
        return {c: 0 for c in 색들}
    if 조건["덜어쓰기"]:
        # 통에 담긴 색의 집합 S가 만들 수 있는 차례를 가지는지 — 작은 집합부터 넓혀 간다
        best = {}
        가능 = {frozenset()}
        frontier = {frozenset()}
        for _ in range(len(색들)):
            nxt = set()
            for S in frontier:
                쓸수 = 기본 | S
                for 짝, 결과 in 섞기표.items():
                    if 결과 not in S and 짝 <= 쓸수:
                        T = S | {결과}
                        if T not in 가능:
                            가능.add(T); nxt.add(T)
            frontier = nxt
        for S in 가능:
            for c in S:
                best[c] = min(best.get(c, 99), len(S))
        return best
    # 덜어 쓰지 못하면: 재료마다 통을 따로 써야 한다(나무 모양의 섞기 횟수)
    memo = {}
    def tree(c):
        if c in 기본:
            return 0
        if c in memo:
            return memo[c]
        memo[c] = 99
        v = min((sum(tree(x) for x in 짝) + 1 for 짝, r in 섞기표.items() if r == c), default=99)
        memo[c] = v
        return v
    return {c: tree(c) for c in 색들}


def 만들수있는색():
    b = 비용()
    한도 = 통수 if 조건["통4개"] else 99
    return sorted(c for c, v in b.items() if v <= 한도)


def 답():
    return len(만들수있는색())


def 오답값():
    b = 비용()
    return {
        "①": "통에 담긴 색을 다시 섞는 데 쓸 수 있다는 점을 놓쳐 기본 물감끼리 섞은 주황ㆍ초록ㆍ보라ㆍ하늘만 센 값(4가지)",
        "②": sum(1 for v in b.values() if v <= 3),   # 마지막 색을 담을 통을 재료 통과 따로 한 번 더 세어 통 3개 안에서 만드는 색만 센 값 — 7
        "③": "통에 담긴 색을 한 번만 쓸 수 있다고 보아(덜어 쓰기를 놓침) 같은 색이 재료로 두 번 들어가면 통을 따로 센 값(8가지)",
        "⑤": sum(1 for v in b.values() if v <= 5),   # 마지막에 만든 색도 통에 담아야 한다는 점을 놓쳐 재료 통만 4개 이하로 센 값 — 12
    }


if __name__ == "__main__":
    print(답(), 만들수있는색(), 비용())
    for k in 조건:
        조건[k] = False; print(k, 답()); 조건[k] = True
