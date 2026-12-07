# 34번 모형 — 甲이 작성, 乙이 검토하는 보고서 A ～ E를 모두 제출하는 최소 일수
from itertools import permutations

보고서 = "ABCDE"
작성 = {"A": 2, "B": 4, "C": 1, "D": 2, "E": 1}   # 일
검토 = {"A": 1, "B": 4, "C": 3, "D": 2, "E": 1}

조건 = {
    "한번에하나": True,   # 규칙 1: 각자 하루에 한 보고서만, 시작하면 끝날 때까지 그 보고서만
    "작성뒤검토": True,   # 규칙 2: 작성을 끝낸 다음 날부터 검토
    "동시진행": True,     # 규칙 3: 甲은 乙이 검토하는 동안에도 다른 보고서를 작성
    "차례자유": True,     # 규칙 4: 처리 차례는 각자 정한다(끄면 표의 차례 A ～ E)
}


def 마친날(작성차례, 검토차례):
    """1일에 시작. 반환값은 마지막 보고서를 제출한 날(일째)."""
    if not 조건["한번에하나"]:
        # 여러 보고서를 한꺼번에 다룰 수 있으면 보고서마다 따로 진행
        if 조건["작성뒤검토"]:
            return max(작성[x] + 검토[x] for x in 보고서)
        return max(max(작성.values()), max(검토.values()))
    끝 = {}
    t = 0
    if 조건["동시진행"]:
        for x in 작성차례:
            t += 작성[x]
            끝[x] = t                      # x의 작성은 t일째에 끝난다
        u = 0
        for x in 검토차례:
            시작가능 = 끝[x] if 조건["작성뒤검토"] else 0
            u = max(u, 시작가능) + 검토[x]  # 다음 날부터 검토 → u+1일째부터 검토[x]일
        return u
    # 동시 진행이 안 되면: 한 보고서를 작성ㆍ검토까지 마친 뒤 다음 보고서
    for x in 작성차례:
        t += 작성[x] + 검토[x]
    return t


def 답():
    if 조건["차례자유"]:
        return min(마친날(p, q) for p in permutations(보고서) for q in permutations(보고서))
    return 마친날(보고서, 보고서)


def 오답값():
    짧은작성 = sorted(보고서, key=lambda c: (작성[c], c))   # C, E, A, D, B
    긴검토 = sorted(보고서, key=lambda c: (-검토[c], c))    # B, C, D, A, E
    return {
        "②": 마친날(짧은작성, 짧은작성),                    # 작성 일수가 짧은 보고서부터 처리(14)
        "③": 마친날(긴검토, 긴검토),                        # 검토 일수가 긴 보고서부터 처리(15)
        "④": 마친날(보고서, 보고서),                        # 표의 차례 A ～ E대로 처리(16)
        "⑤": sum(작성.values()) + sum(검토.values()),       # 한 보고서의 검토가 끝난 뒤 다음 보고서를 작성한다고 봄(21)
    }


if __name__ == "__main__":
    print(답(), 오답값())
    print(마친날("CDBEA", "CDBEA"))
    for c in 조건:
        조건[c] = False; print(c, 답()); 조건[c] = True
