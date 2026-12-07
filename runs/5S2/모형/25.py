"""25 구직급여 — 지문 조건을 그대로 옮긴 모형."""
from datetime import date


def 개월(a, b):
    """a(1일)부터 b(말일)까지 양끝을 넣은 개월 수 — <상황>의 기간은 모두 1일 시작, 말일 끝."""
    from calendar import monthrange
    assert a.day == 1 and b.day == monthrange(b.year, b.month)[1]
    return (b.year - a.year) * 12 + (b.month - a.month) + 1


def 더하기_개월(d, n):
    y, m = divmod(d.month - 1 + n, 12)
    return date(d.year + y, m + 1, d.day)


표 = {  # 연령 구분 → 피보험기간 구간별 일수
    "50미만": [120, 150, 180, 210, 240],
    "50이상": [120, 180, 210, 240, 270],
}


def 구간(월):
    y = 월 / 12
    for i, lim in enumerate([1, 3, 5, 10]):
        if y < lim:
            return i
    return 4


def 소정급여일수(b취득, 받음=False, 나이=51):
    a시작, a끝, a상실 = date(2019, 7, 1), date(2022, 6, 30), date(2022, 7, 1)
    b끝 = date(2026, 8, 31)
    월 = 개월(b취득, b끝)
    if b취득 <= 더하기_개월(a상실, 36) and not 받음:   # 3년 이내 재취득, 구직급여 받지 않음
        월 += 개월(a시작, a끝)
    return 표["50이상" if 나이 >= 50 else "50미만"][구간(월)]


일액 = 100000 * 60 // 100


def 수급기간_끝(불가_개월=0):
    시작 = date(2026, 9, 1)                         # 이직일 다음 날
    끝다음 = 더하기_개월(시작, 12 + 불가_개월)
    return date.fromordinal(끝다음.toordinal() - 1) if 끝다음.day == 1 else 끝다음


def 보기():
    return {
        "ㄱ": 소정급여일수(date(2024, 3, 1)) * 일액 == 14_400_000,
        "ㄴ": 소정급여일수(date(2025, 10, 1)) == 210,
        "ㄷ": 소정급여일수(date(2024, 3, 1), 받음=True) == 180,
        "ㄹ": date(2028, 3, 15) <= 수급기간_끝(6),
    }


if __name__ == "__main__":
    print(소정급여일수(date(2024, 3, 1)), 소정급여일수(date(2025, 10, 1)), 소정급여일수(date(2024, 3, 1), True), 수급기간_끝(6), 보기())
