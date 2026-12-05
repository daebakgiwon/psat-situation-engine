# 9번 모형 — 다섯 동아리(甲 ～ 戊), 월 ～ 금 하루 한 동아리, 주제 다섯
from itertools import permutations

C = "甲乙丙丁戊"
T = ["역사", "환경", "경제", "음악", "미술"]
조건 = {"경제월요일": True, "음악다음미술": True, "甲수요일": True, "乙丙사흘": True,
        "丁환경": True, "丁戊뒤": True, "戊역사아님": True}


def _해(음미거꾸로=False, 乙丙거꾸로=False, 丁戊거꾸로=False):
    r = []
    for order in permutations(C):
        day = {c: i + 1 for i, c in enumerate(order)}
        for tp in permutations(T):
            top = {order[i]: tp[i] for i in range(5)}
            dt = {tp[i]: i + 1 for i in range(5)}
            if 조건["경제월요일"] and dt["경제"] != 1:
                continue
            if 조건["음악다음미술"]:
                if (dt["음악"] != dt["미술"] + 1) if 음미거꾸로 else (dt["미술"] != dt["음악"] + 1):
                    continue
            if 조건["甲수요일"] and day["甲"] != 3:
                continue
            if 조건["乙丙사흘"]:
                if (day["乙"] - day["丙"] != 3) if 乙丙거꾸로 else (day["丙"] - day["乙"] != 3):
                    continue
            if 조건["丁환경"] and top["丁"] != "환경":
                continue
            if 조건["丁戊뒤"]:
                if (day["丁"] > day["戊"]) if 丁戊거꾸로 else (day["丁"] < day["戊"]):
                    continue
            if 조건["戊역사아님"] and top["戊"] == "역사":
                continue
            r.append([top["甲"], top["丙"]])
    return r


def 모든해():
    return _해()


def 답():
    s = {tuple(x) for x in _해()}
    assert len(s) == 1
    return list(s.pop())


def 오답값():
    return {
        "②": sorted({tuple(x) for x in _해(음미거꾸로=True)})[0],    # 미술 다음 날 음악으로 거꾸로 읽음 → 음악ㆍ역사
        "③": sorted({tuple(x) for x in _해(丁戊거꾸로=True)})[0],    # 丁이 戊보다 먼저 발표했다고 읽음 → 역사ㆍ음악
        "④": ["음악", "미술"],   # 戊역사아님을 빠뜨리면 (음악, 미술)ㆍ(미술, 역사) 둘이 되고, 앞 경우만 보고 고름
        "⑤": ["미술", "음악"],   # 丙이 발표하고 사흘 뒤 乙로 거꾸로 읽으면 나오는 경우 가운데 하나
    }
