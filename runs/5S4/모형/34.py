# 34번 모형 — 직원 8명, 각자 우산 2개(월요일 아침에는 모두 집에).
# 출근 때 비: 집에 우산이 있는 직원은 1개를 쓰고 와서 우산꽂이에 꽂는다. 비가 안 오면 가져오지 않는다.
# 퇴근 때 비: 우산꽂이에 자기 우산이 있는 직원은 그중 1개를 쓰고 간다.
# 퇴근 때 갬: 우산꽂이에 자기 우산이 있는 직원은 1개를 가져가거나 하나도 가져가지 않는다(= 두고 감).
# 기록: 요일별 (출근 때 비?, 퇴근 때 비?, 퇴근 뒤 우산꽂이의 우산 수). 묻는 것: 두고 간 적이 있는 직원의 최소 인원.
from itertools import product

N = 8
기록 = [("월", True, False, 3), ("화", True, False, 6), ("수", False, True, 1), ("목", True, False, 7)]

조건 = {
    "우산2개": True,     # 끄면: 직원마다 우산이 1개
    "비저녁1개만": True, # 끄면: 퇴근 때 비가 오면 자기 우산을 모두 가져간다
    "월기록": True,      # 끄면: 그날 우산 수를 모른다
    "화기록": True,
    "수기록": True,
    "목기록": True,
}


def 하루(무리, 아침비, 저녁비, e):
    """무리: {(꽂이에 있는 수, 두고간적): 인원}. 기록 e(None이면 아무 값)에 맞는 다음 무리들."""
    K = 2 if 조건["우산2개"] else 1
    p = {}
    for (s, f), c in 무리.items():
        ns = s + 1 if (아침비 and s < K) else s
        p[(ns, f)] = p.get((ns, f), 0) + c
    out = []
    if 저녁비:
        q = {}
        for (s, f), c in p.items():
            ns = max(s - 1, 0) if 조건["비저녁1개만"] else 0
            q[(ns, f)] = q.get((ns, f), 0) + c
        if e is None or sum(s * c for (s, f), c in q.items()) == e:
            out.append(q)
        return out
    있음 = [k for k in p if k[0] >= 1]
    for 둠 in product(*[range(p[k] + 1) for k in 있음]):
        q = {k: v for k, v in p.items() if k[0] == 0}
        for (s, f), d in zip(있음, 둠):
            if d:
                q[(s, 1)] = q.get((s, 1), 0) + d          # 하나도 가져가지 않음 → 두고 간 직원
            if p[(s, f)] - d:
                q[(s - 1, f)] = q.get((s - 1, f), 0) + p[(s, f)] - d
        if e is None or sum(s * c for (s, f), c in q.items()) == e:
            out.append(q)
    return out


def 끝무리들():
    무리들 = [{(0, 0): N}]
    for 요일, 아침, 저녁, e in 기록:
        e = e if 조건[요일 + "기록"] else None
        nxt = {}
        for m in 무리들:
            for q in 하루(m, 아침, 저녁, e):
                nxt[tuple(sorted((k, v) for k, v in q.items() if v))] = q
        무리들 = list(nxt.values())
    return 무리들


def 답():
    m = 끝무리들()
    return min(sum(c for (s, f), c in q.items() if f) for q in m) if m else None


def 오답값():
    return {
        "①": 4,   # 수요일 기록을 쓰지 않고 목요일 7개를 누구나 2개씩 둘 수 있다고 보아 올림(7 ÷ 2) = 4
        "②": 5,   # 화요일 6개(2개 둔 사람 1명 + 1개씩 4명)만 따지고 목요일을 놓친 값
        "④": 7,   # 우산꽂이에 우산을 2개 둘 수 있다는 점을 놓쳐 목요일의 7개를 7명으로 본 값
        "⑤": 8,   # 최소 인원 대신 가능한 최대 인원을 구한 값
    }


if __name__ == "__main__":
    print(답(), len(끝무리들()))
    for k in 조건:
        조건[k] = False; print(k, 답()); 조건[k] = True
