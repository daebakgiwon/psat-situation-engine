# 29번 모형 — 탁구 복식 서브 기록으로 A팀 점수의 최솟값.
# A팀 甲ㆍ乙, B팀 丙ㆍ丁. 서브 한 번에 한 팀이 1점. 서브권은 A팀부터 2점마다 넘어감.
# 서브권을 가진 팀은 서브 자리의 선수가 서브. 서브한 팀이 점수를 얻으면 그 팀 두 선수가 자리를 바꿈.
# 첫 12점의 서브 기록(□는 지워짐: 2ㆍ5ㆍ6ㆍ7번째), 6점째가 끝났을 때 동점.
import itertools

조건 = {"서브한 팀 득점 때만 바꿈": True, "6점째 동점": True, "기록 9ㆍ10번째": True}
기록 = ["甲", None, "丙", "丁", None, None, None, "丁", "甲", "乙", "丁", "丙"]
짝 = {"甲": "乙", "乙": "甲", "丙": "丁", "丁": "丙"}


def 서브기록(결과, B시작="丙"):
    """결과[i] = True 이면 i+1번째 점수를 A팀이 얻음."""
    자리 = {"A": "甲", "B": B시작}
    out = []
    for i, a in enumerate(결과):
        팀 = "A" if (i // 2) % 2 == 0 else "B"
        out.append(자리[팀])
        서브팀득점 = a if 팀 == "A" else (not a)
        바꿈 = 서브팀득점 if 조건["서브한 팀 득점 때만 바꿈"] else (not 서브팀득점)
        if 바꿈:
            자리[팀] = 짝[자리[팀]]
    return out


def 맞음(s):
    rec = list(기록)
    if not 조건["기록 9ㆍ10번째"]:
        rec[8] = rec[9] = None
    return all(r is None or r == x for r, x in zip(rec, s))


def 경우들():
    B시작들 = ["丙", "丁"]   # 시작 자리는 지문에 없고 기록(3번째 丙)이 정한다
    out = []
    for 결과 in itertools.product([True, False], repeat=12):
        if 조건["6점째 동점"] and sum(결과[:6]) != 3:
            continue
        if any(맞음(서브기록(결과, b)) for b in B시작들):
            out.append(결과)
    return out


def 답():
    return min(sum(r) for r in 경우들())


def 오답_거꾸로():
    조건["서브한 팀 득점 때만 바꿈"] = False      # 자리 바꿈을 '서브한 팀이 점수를 잃을 때'로 거꾸로 읽음 → 4
    v = 답()
    조건["서브한 팀 득점 때만 바꿈"] = True
    return v


def 오답값():
    e = 경우들()
    return {
        "①": 오답_거꾸로(),
        "③": min(sum(r) for r in e if r[11]),          # 12번째 점수는 서브 선수가 바뀌지 않았다고 보아 B팀이 잃었다고 봄 → 7
        "④": max(sum(r) for r in e),                   # 마지막 서브(10ㆍ12번째)를 모두 A팀 득점으로 봄 = 최댓값 8
        "⑤": "6점째 동점 조건을 빠뜨리면 A팀 점수는 2 ～ 10점이 될 수 있는데, 그 가운데 최댓값을 고른 값 10점",
    }


if __name__ == "__main__":
    e = 경우들()
    print(len(e), 답(), 오답값())
    for c in 조건:
        조건[c] = False
        print(c, "끔 →", 답())
        조건[c] = True
