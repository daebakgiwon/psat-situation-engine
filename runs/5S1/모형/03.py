# 03 옥외광고물 통지 기간과 수리 간주 — 지문 조건을 그대로 옮김
from datetime import date, timedelta

기간 = {"허가": 10, "변경허가": 10, "신고": 5, "변경신고": 5}
심의기간 = 20


def 끝난날(받은날, 종류, 심의):
    n = 심의기간 if 심의 else 기간[종류]
    # ※ 받은 날의 다음 날부터 센다 → 받은 날 + n일이 기간의 끝
    return 받은날 + timedelta(days=n)


def 간주일(받은날, 종류, 심의):
    return 끝난날(받은날, 종류, 심의) + timedelta(days=1)


def 선지():
    y = 2026
    s1 = False  # 제1항 후단: 변경하려는 경우에도 신고하여야 한다
    s2 = 끝난날(date(y, 4, 1), "신고", False) == date(y, 4, 11)
    s3 = (심의기간 == 10)  # 심의 대상은 20일
    s4 = 간주일(date(y, 5, 1), "변경허가", True) == date(y, 5, 22)
    s5 = 간주일(date(y, 6, 3), "허가", False) == date(y, 6, 13)
    return [s1, s2, s3, s4, s5]


if __name__ == "__main__":
    print(선지())
