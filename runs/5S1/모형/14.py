# 14번 모형 — 택배 배송 순서(한 번에 2개씩, 남은 것이 1개면 1개)
# 배송지는 물류센터에서 뻗은 한 도로 위 3, 6, 9, 12, 15 km. 가까운 곳부터 배송 후 귀환. 36 km/h.
from itertools import combinations

거리 = [3, 6, 9, 12, 15]
속력 = 36  # km/h


def 모든시간():
    """조건대로 배송하는 모든 경우의 소요 시간(분)."""
    out = set()

    def rec(남은, km):
        if not 남은:
            out.add(km * 60 / 속력)
            return
        k = 2 if len(남은) >= 2 else 1
        for 실은 in combinations(남은, k):
            나머지 = tuple(x for x in 남은 if x not in 실은)
            # 가까운 곳부터 배송하고 돌아오므로 가장 먼 배송지까지 왕복
            rec(나머지, km + 2 * max(실은))

    rec(tuple(거리), 0)
    return out


def 글(분):
    분 = int(round(분))
    h, m = divmod(분, 60)
    if h and m:
        return f"{h}시간 {m}분"
    return f"{h}시간" if h else f"{m}분"


def 답():
    t = 모든시간()
    return 글(max(t) - min(t))


def 오답값():
    분 = lambda km: km * 60 / 속력
    return {
        "①": 글(분((15 + 12 + 9) - (15 + 9 + 3))) + " — 돌아오는 길을 빼고 편도로만 셈",
        "②": 글(분(2 * ((6 + 12 + 15) - (15 + 9 + 3)))) + " — 최대를 가까운 것끼리 짝지은 (3, 6)ㆍ(9, 12)ㆍ(15)로 봄",
        "④": 글(분(2 * sum(거리) - 2 * (6 + 12 + 15))) + " — 최대에서 2개씩 싣는 규칙을 무시하고 최소를 가까운 것끼리 짝지음",
        "⑤": 글(분(2 * sum(거리) - 2 * (15 + 9 + 3))) + " — 최대에서 2개씩 싣는 규칙을 무시(하나씩 배송)",
    }
