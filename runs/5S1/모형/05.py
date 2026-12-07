# 05 청약철회등 — 지문 조건을 그대로 옮김. 첫날을 넣는 셈과 빼는 셈을 모두 돌려 판정이 같은지 본다.
from datetime import date, timedelta


def 끝(기산일, 일수, 첫날산입):
    return 기산일 + timedelta(days=일수 - 1 if 첫날산입 else 일수)


def 월더하기(d, m):
    y, mo = d.year + (d.month - 1 + m) // 12, (d.month - 1 + m) % 12 + 1
    return date(y, mo, d.day)


def 판정(첫날산입):
    y = 2026
    # ① 서면 3/2, 공급 3/5(서면보다 늦음) → 공급일부터 7일. 3/11 발송 → 발송한 날 효력
    s1 = date(y, 3, 11) <= 끝(date(y, 3, 5), 7, 첫날산입)
    # ② 서면ㆍ공급 4/1, 약정 14일(7일보다 김) → 14일. 단순 변심이라 제2항 없음
    s2 = date(y, 4, 20) <= 끝(date(y, 4, 1), max(7, 14), 첫날산입)
    # ③ 공급 1/10, 안 날 2/20, 철회 4/25: 공급일부터 3개월, 안 날부터 30일
    a = date(y, 4, 25) <= 월더하기(date(y, 1, 10), 3)
    b = date(y, 4, 25) <= 끝(date(y, 2, 20), 30, 첫날산입)
    s3 = a and b
    assert not (a or b)  # 두 기한을 모두 넘김 → 어느 읽기로도 거짓
    # ④ 발송 5/7, 도달 5/10 → 효력은 발송한 날(5/7)
    s4 = date(y, 5, 7) == date(y, 5, 10)
    # ⑤ 주소 없는 서면, 주소를 알 수 있었던 날 6/15 → 7일. 6/18에 '할 수 없다'는 진술
    s5 = not (date(y, 6, 18) <= 끝(date(y, 6, 15), 7, 첫날산입))
    return [s1, s2, s3, s4, s5]


def 선지():
    r = 판정(False)
    assert r == 판정(True)
    return r


if __name__ == "__main__":
    print(선지())
