# 33번 모형 — 甲식당은 나흘 전, 乙식당은 엿새 전과 같은 메뉴. 12월 24일 두 식당의 메뉴
from itertools import product
메뉴 = ("국수", "덮밥", "비빔밥")

def 날(패턴, d):          # 12월 d일의 메뉴(패턴은 12월 1일부터 한 주기)
    return 패턴[(d - 1) % len(패턴)]

def 모든해():
    해 = []
    for 갑 in product(메뉴, repeat=4):
        # 조건 1: 12월에 甲은 같은 메뉴를 이틀 연속 내지 않았고, 세 메뉴를 모두 냈다
        if any(날(갑, d) == 날(갑, d + 1) for d in range(1, 31)):
            continue
        if len({날(갑, d) for d in range(1, 32)}) != 3:
            continue
        # 조건 4: 12월 10일 甲은 덮밥
        if 날(갑, 10) != "덮밥":
            continue
        for 을 in product(메뉴, repeat=6):
            # 조건 2: 12월에 두 식당이 같은 날 같은 메뉴를 낸 적이 없다
            if any(날(갑, d) == 날(을, d) for d in range(1, 32)):
                continue
            # 조건 3: 12월 1일 ～ 12일 乙이 국수를 낸 날은 덮밥ㆍ비빔밥을 낸 날보다 각각 많다
            c = {m: sum(날(을, d) == m for d in range(1, 13)) for m in 메뉴}
            if not (c["국수"] > c["덮밥"] and c["국수"] > c["비빔밥"]):
                continue
            해.append([날(갑, 24), 날(을, 24)])
    return 해

def 답():
    v = {tuple(x) for x in 모든해()}
    return list(v.pop()) if len(v) == 1 else None
