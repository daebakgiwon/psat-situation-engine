# 24 통신판매 청약철회 — 효력과 반환 비용
from datetime import date, timedelta
조건 = {
    "공급늦음_단서": True,   # 제1항 제1호 단서: 서면보다 공급이 늦으면 공급일부터 7일
    "약정기간": True,        # 제1항 괄호: 더 긴 약정 기간
    "광고_3개월": True,      # 제2항: 공급일부터 3개월
    "광고_30일": True,       # 제2항: 안 날부터 30일
    "발송주의": True,        # 제3항: 발송한 날에 효력
    "비용_구분": True,       # 제□□조: 제1항은 소비자, 제2항은 판매자 부담
}
Y = 2026
D = lambda m, d: date(Y, m, d)
물건 = {
    "셔츠":   dict(서면=D(3, 5), 공급=D(3, 9), 약정=None, 광고=True, 안날=D(6, 1), 발송=D(6, 12), 도착=None),
    "이어폰": dict(서면=D(3, 2), 공급=D(3, 9), 약정=None, 광고=False, 안날=None, 발송=D(3, 14), 도착=D(3, 18)),
    "원피스": dict(서면=D(3, 5), 공급=D(3, 9), 약정=None, 광고=True, 안날=D(5, 25), 발송=D(6, 5), 도착=None),
    "운동화": dict(서면=D(3, 3), 공급=D(3, 3), 약정=14, 광고=False, 안날=None, 발송=D(3, 15), 도착=None),
}


def 효력(c):
    날 = c["발송"] if 조건["발송주의"] or not c["도착"] else c["도착"]
    if c["광고"]:
        ok = True
        if 조건["광고_3개월"]:
            ok &= 날 <= c["공급"].replace(month=c["공급"].month + 3)
        if 조건["광고_30일"]:
            ok &= 날 <= c["안날"] + timedelta(days=30)
        return ok
    기산 = c["공급"] if (조건["공급늦음_단서"] and c["공급"] > c["서면"]) else c["서면"]
    일 = max(7, c["약정"] or 0) if 조건["약정기간"] else 7
    return 날 <= 기산 + timedelta(days=일)


def 판매자부담(c):
    return c["광고"] if 조건["비용_구분"] else False


def 보기():
    s, e, o, u = (물건[k] for k in ("셔츠", "이어폰", "원피스", "운동화"))
    return {"ㄱ": 효력(s), "ㄴ": 효력(e), "ㄷ": 효력(o) and 판매자부담(o), "ㄹ": 효력(u) and not 판매자부담(u)}


if __name__ == "__main__":
    print(보기())
