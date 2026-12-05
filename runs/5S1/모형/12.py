# 12번 모형 — 청구기호 확인 숫자
# 첫째 자리: 주제 숫자(철학 1, 사회 3, 역사 6, 문학 8)
# 둘째 자리: 출판연도 끝자리(0 ～ 9), 셋째 자리: 같은 주제 안에서 들여온 차례(1 ～ 9)
# 넷째 자리: 첫째×3 + 둘째×2 + 셋째×1 의 일의 자리
# 사서는 적힌 첫째 ～ 셋째 자리로 확인 숫자를 다시 계산해 넷째 자리와 다르면 잘못 적은 것을 알아챈다.
주제 = {"철학": 1, "사회": 3, "역사": 6, "문학": 8}


def 확인(a, b, c):
    return (3 * a + 2 * b + c) % 10


def 청구기호들(주제들=None):
    for s, a in 주제.items():
        if 주제들 and s not in 주제들:
            continue
        for b in range(10):
            for c in range(1, 10):
                yield (a, b, c, 확인(a, b, c))


def 알아챔(적힌):
    a, b, c, d = 적힌
    return 확인(a, b, c) != d


def 보기():
    # ㄱ: 둘째 자리 숫자 하나만 잘못 적으면 알아챈다
    ㄱ = all(알아챔((a, b2, c, d)) for a, b, c, d in 청구기호들() for b2 in range(10) if b2 != b)
    # ㄴ: 둘째ㆍ셋째 자리를 서로 바꾸어 적으면(두 숫자가 다를 때) 알아챈다
    ㄴ = all(알아챔((a, c, b, d)) for a, b, c, d in 청구기호들() if b != c)
    # ㄷ: 역사 도서에서 첫째ㆍ셋째 자리를 서로 바꾸어 적으면(두 숫자가 다를 때) 알아챈다
    ㄷ = all(알아챔((c, b, a, d)) for a, b, c, d in 청구기호들({"역사"}) if a != c)
    return {"ㄱ": ㄱ, "ㄴ": ㄴ, "ㄷ": ㄷ}


def 반례():
    ㄱ = next(((a, b, c, d), (a, b2, c, d)) for a, b, c, d in 청구기호들() for b2 in range(10)
             if b2 != b and not 알아챔((a, b2, c, d)))
    ㄷ = next(((a, b, c, d), (c, b, a, d)) for a, b, c, d in 청구기호들({"역사"})
             if a != c and not 알아챔((c, b, a, d)))
    return {"ㄱ": ㄱ, "ㄷ": ㄷ}

