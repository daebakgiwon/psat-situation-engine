"""38 문화예술 지원사업 대상 선정(겉속판) — 지문의 규칙을 그대로 옮김(v0.3: 조건 빼보기)."""
from fractions import Fraction as F

조건 = {
    "지원이력": True,    # 2025년 이후 이 사업의 지원을 받은 단체 제외
    "자부담": True,      # 자부담액이 총사업비의 20 % 이상(20 % 포함)
    "가점": True,        # 문화소외지역 공연 1회당 2점
    "가점상한": True,    # 가점은 6점까지
    "동점": True,        # 최종 점수가 같으면 예술성 점수가 높은 단체
}

# 단체: (최근 지원 연도, 총사업비 만 원, 자부담액 만 원, 예술성, 실현가능성, 파급효과, 소외지역 공연 횟수)
단체 = {
    "A": (2022, 5000, 1000, 34, 25, 22, 3),
    "B": (None, 4000, 1000, 36, 24, 23, 1),
    "C": (2025, 6000, 1500, 37, 27, 24, 0),
    "D": (2023, 8000, 1500, 35, 26, 24, 2),
    "E": (None, 6000, 1800, 31, 25, 25, 5),
}
선지 = {"①": "A", "②": "B", "③": "C", "④": "D", "⑤": "E"}


def 자격(n):
    연도, 총, 자, *_ = 단체[n]
    if 조건["지원이력"] and 연도 is not None and 연도 >= 2025:
        return False
    if 조건["자부담"] and F(자, 총) < F(20, 100):
        return False
    return True


def 점수(n):
    _, _, _, 예, 실, 파, 회 = 단체[n]
    가 = 2 * 회 if 조건["가점"] else 0
    if 조건["가점상한"]:
        가 = min(가, 6)
    return 예 + 실 + 파 + 가


def 답():
    ok = [n for n in 단체 if 자격(n)]
    best = max(점수(n) for n in ok)
    win = [n for n in ok if 점수(n) == best]
    if 조건["동점"] and len(win) > 1:
        m = max(단체[n][3] for n in win)
        win = [n for n in win if 단체[n][3] == m]
    return win[0] if len(win) == 1 else win


def 오답값():
    놓침 = {"②": "가점", "③": "지원이력", "④": "자부담", "⑤": "가점상한"}
    out = {}
    for c, k in 놓침.items():
        조건[k] = False
        out[c] = 답()
        조건[k] = True
    return out


if __name__ == "__main__":
    for n in 단체:
        print(n, 자격(n), 점수(n), F(단체[n][2], 단체[n][1]))
    print(답(), 오답값())
