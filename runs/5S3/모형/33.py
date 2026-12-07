# 33번 모형 — 구민 축제 안내소 자원봉사자 甲 ～ 戊를 오전조ㆍ오후조ㆍ저녁조에 배정
from itertools import product

조시간 = {"오전": (9, 13), "오후": (12, 17), "저녁": (16, 22)}
인원 = {"오전": 2, "오후": 2, "저녁": 1}
사람 = ["甲", "乙", "丙", "丁", "戊"]
가능 = {"甲": (9, 17), "乙": (8, 17), "丙": (9, 22), "丁": (10, 18), "戊": (9, 18)}
경험 = {"甲": False, "乙": True, "丙": True, "丁": False, "戊": True}
누적 = {"甲": 34, "乙": 13, "丙": 27, "丁": 16, "戊": 12}   # 축제 전 올해 누적 봉사 시간

조건 = {
    "시간포함": True,   # 기준 1: 봉사 가능 시간이 근무 시간 전체를 포함
    "인원": True,       # 기준 2: 오전 2, 오후 2, 저녁 1
    "경험자": True,     # 기준 3: 근무조마다 경험자 1명 이상
    "상황": True,       # <상황>: 축제 뒤 戊의 누적 시간이 나머지 넷 누구보다도 적음(동점 불가)
}


양끝 = False   # 오답 재현용: 근무 시간을 '끝 시각 − 시작 시각 + 1'로 센 경우


def 길이(조):
    s, e = 조시간[조]
    return e - s + (1 if 양끝 else 0)


def 축제후(b, d):
    return 누적[d] + 길이(b[d])


def 배정들(방식="전체", 동점허용=False):
    out = []
    for ps in product(조시간, repeat=5):
        b = dict(zip(사람, ps))
        ok = True
        for d in 사람:
            s, e = 가능[d]
            cs, ce = 조시간[b[d]]
            if 방식 == "끝만":
                if e < ce:
                    ok = False
            elif 방식 == "겹침":
                if e <= cs or s >= ce:
                    ok = False
            elif 조건["시간포함"] and not (s <= cs and e >= ce):
                ok = False
        if not ok:
            continue
        if 조건["인원"] and any(ps.count(c) != 인원[c] for c in 조시간):
            continue
        if not 조건["인원"] and any(ps.count(c) == 0 for c in 조시간):
            continue
        if 조건["경험자"] and any(not any(경험[d] for d in 사람 if b[d] == c) for c in 조시간):
            continue
        if 조건["상황"]:
            무 = 축제후(b, "戊")
            남 = [축제후(b, d) for d in 사람 if d != "戊"]
            if not (all(무 <= x for x in 남) if 동점허용 else all(무 < x for x in 남)):
                continue
        out.append(b)
    return out


def 오전합(b):
    return sum(축제후(b, d) for d in 사람 if b[d] == "오전")


def 모든해():
    return sorted({오전합(b) for b in 배정들()})


def 답():
    v = 모든해()
    return v[0] if len(v) == 1 else v


def 오답값():
    정답값 = 답()

    def 새값(키):
        조건[키] = False
        v = sorted({오전합(b) for b in 배정들()} - {정답값})
        조건[키] = True
        return v[0] if len(v) == 1 else v
    return {
        "①": 새값("경험자"),                                                  # 경험자 기준을 놓쳐 甲을 오후조에 둔 값(33)
        "②": sorted({오전합(b) for b in 배정들("끝만")} - {정답값})[0],        # 끝 시각만 보아 丁을 오전조에 둔 값(36)
        "④": sorted({오전합(b) for b in 배정들(동점허용=True)} - {정답값})[0], # 戊와 乙이 같은 경우도 <상황>에 맞는다고 보아 乙을 오전조에 둔 값(55)
        "⑤": 양끝값(),                                                        # 근무 시간을 양 끝 시각을 모두 넣어 1시간씩 더 센 값(56)
    }


def 양끝값():
    global 양끝
    양끝 = True
    v = 모든해()
    양끝 = False
    return v[0] if len(v) == 1 else v


if __name__ == "__main__":
    for b in 배정들(): print(b)
    print(답(), 오답값())
    for c in 조건:
        조건[c] = False; print(c, 모든해()); 조건[c] = True
