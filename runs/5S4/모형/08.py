# 8번 모형 — 1평 = 400/121 ㎡, 공급면적 = 전용 + 주거공용, 평으로 나타낸 값의 소수점 아래를 버려 n평형
from fractions import Fraction as F
import math

조건 = {"공용더함": True, "환산": True, "버림": True, "전용빼기": True, "1제곱미터단위": True}


def 평(면적, 어림=False):
    return F(면적) / (F(33, 10) if 어림 or not 조건["환산"] else F(400, 121))


def 가(어림=False):
    공급 = 75 + (24 if 조건["공용더함"] else 0)
    v = 평(공급, 어림)
    return math.floor(v) if 조건["버림"] else round(v)


def 나(어림=False, 전용빼기=True):
    필요 = 33 * (F(33, 10) if 어림 or not 조건["환산"] else F(400, 121))   # 33평 이상인 공급면적
    공용 = 필요 - (80 if 전용빼기 and 조건["전용빼기"] else 0)
    return math.ceil(공용) if 조건["1제곱미터단위"] else float(공용)


def 답():
    return [가(), 나()]


def 오답값():
    return {
        "②": [가(), 나(전용빼기=False)],          # 전용면적을 빼지 않음 → 29 ∣ 110
        "③": [가(어림=True), 나(어림=True)],      # 1평 ≈ 3.3 ㎡ → 30 ∣ 29
        "④": [가(어림=True), 나()],               # (가)만 어림 → 30 ∣ 30
        "⑤": [가(어림=True), 나(전용빼기=False)],  # 30 ∣ 110
    }


if __name__ == "__main__":
    print(답(), 오답값())
