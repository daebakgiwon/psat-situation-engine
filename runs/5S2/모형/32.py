# 32번 모형 — 낱말 6개 송신, 서로 다른 두 자모가 쓰인 모든 자리에서 잘못 수신, 5개 낱말이 달라짐
from itertools import combinations
낱말 = {"바다": "ㅂㅏㄷㅏ", "고기": "ㄱㅗㄱㅣ", "하루": "ㅎㅏㄹㅜ",
       "피리": "ㅍㅣㄹㅣ", "감자": "ㄱㅏㅁㅈㅏ", "너구리": "ㄴㅓㄱㅜㄹㅣ"}
자음 = set("ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ")
자모 = sorted(set("".join(낱말.values())))

def 달라진(짝):
    return [w for w, j in 낱말.items() if any(c in j for c in 짝)]

def 가능한짝():
    return [짝 for 짝 in combinations(자모, 2) if len(달라진(짝)) == 5]

def 보기():
    P = 가능한짝()
    ㄱ = all("ㄱ" in 짝 for 짝 in P)                       # ㄱ이 잘못 수신되었다(반드시)
    ㄴ = any(all(c in 자음 for c in 짝) for 짝 in P)        # 두 자모가 모두 자음일 수 있다
    ㄷ = all("하루" in 달라진(짝) for 짝 in P)              # 하루는 반드시 다르게 수신
    return {"ㄱ": ㄱ, "ㄴ": ㄴ, "ㄷ": ㄷ}
