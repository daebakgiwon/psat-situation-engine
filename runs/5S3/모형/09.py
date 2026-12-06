# 9번 모형 — 가위바위보 10판, 낸 횟수만 기록. 甲이 이긴 판 수로 나올 수 있는 값의 가짓수 ∣ 가장 큰 값
# 가위는 보를, 바위는 가위를, 보는 바위를 이기고, 같은 것을 내면 비긴다.
from itertools import combinations

손 = ["가위", "바위", "보"]
이김 = {(0, 2), (1, 0), (2, 1)}          # (甲이 낸 것, 乙이 낸 것) 가운데 甲이 이기는 짝
甲낸횟수 = (2, 3, 5)
乙낸횟수 = (4, 3, 3)
판수 = 10
조건 = {"비김없음": True, "甲횟수": True, "乙횟수": True}


def _승수들(비김허용=False):
    """판의 순서는 승패에 상관없으므로 (甲, 乙)이 낸 것의 짝별 판 수 x[i][j]를 모두 나열한다."""
    칸 = [(i, j) for i in range(3) for j in range(3)]
    W = set()
    for 칸막이 in combinations(range(판수 + 8), 8):        # 10판을 9칸에 나누는 모든 방법
        끝 = (-1,) + 칸막이 + (판수 + 8,)
        v = [끝[k + 1] - 끝[k] - 1 for k in range(9)]
        x = dict(zip(칸, v))
        if 조건["비김없음"] and not 비김허용 and any(x[(i, i)] for i in range(3)):
            continue
        if 조건["甲횟수"] and any(sum(x[(i, j)] for j in range(3)) != 甲낸횟수[i] for i in range(3)):
            continue
        if 조건["乙횟수"] and any(sum(x[(i, j)] for i in range(3)) != 乙낸횟수[j] for j in range(3)):
            continue
        W.add(sum(x[c] for c in 이김))
    return sorted(W)


def 답():
    W = _승수들()
    return [f"{len(W)}가지", f"{max(W)}판"]


def 오답값():
    W = _승수들()
    욕심최대 = sum(min(甲낸횟수[i], 乙낸횟수[j]) for i, j in 이김)   # 짝마다 이길 수 있는 만큼 이긴다고 본 값 8
    비김 = _승수들(비김허용=True)                                   # '비긴 판은 없었다'를 놓친 값 0 ～ 8
    return {
        "②": [f"{len(range(욕심최대, 0, -3))}가지", f"{욕심최대}판"],   # 최댓값을 8로 잡고 3씩 줄여 8ㆍ5ㆍ2
        "③": [f"{max(W) - min(W) + 1}가지", f"{max(W)}판"],           # 1 ～ 7 사이 모든 수가 나온다고 봄
        "④": [f"{욕심최대 - min(W) + 1}가지", f"{욕심최대}판"],         # 최댓값 8, 1 ～ 8 모두 나온다고 봄
        "⑤": [f"{len(비김)}가지", f"{max(비김)}판"],                  # 비긴 판을 허용
    }


if __name__ == "__main__":
    print(_승수들(), 답(), 오답값())
