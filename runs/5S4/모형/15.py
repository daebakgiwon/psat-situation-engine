# 15번 모형 — 구멍 뚫린 카드 겹치기
# 빨강ㆍ파랑ㆍ노랑 카드 한 장씩, 9칸(자리 1 ～ 9). 칸마다 그 카드 색이 칠해져 있거나(1) 구멍(0).
# 세 카드의 구멍 수는 모두 같다. 위에서 보면 자리마다 칠해진 칸 가운데 맨 위 것의 색, 모두 구멍이면 흰색.
# 甲과 乙이 각자 같은 세 카드를 원하는 순서(위→아래)로 포갬 — 순서는 주어지지 않는다.
# 묻는 것: 세 카드 모두 칠해져 있는 자리의 수.
from itertools import permutations, product

색들 = ["빨", "파", "노"]
甲본 = ["노", "빨", "노",
       "빨", "흰", "노",
       "노", "노", "파"]
乙본 = ["파", "빨", "파",
       "파", "흰", "빨",
       "노", "파", "파"]
조건 = {"구멍 수 같음": True}


def 보임(순서, 칸):          # 순서: 위→아래 색 목록, 칸: {색: 0/1}
    for c in 순서:
        if 칸[c]:
            return c
    return "흰"


def 경우들():
    out = []
    for 甲순서 in permutations(색들):
        for 乙순서 in permutations(색들):
            자리후보 = []
            for i in range(9):
                후보 = []
                for v in product([0, 1], repeat=3):
                    칸 = dict(zip(색들, v))
                    if 보임(甲순서, 칸) == 甲본[i] and 보임(乙순서, 칸) == 乙본[i]:
                        후보.append(칸)
                if not 후보:
                    break
                자리후보.append(후보)
            else:
                for 배치 in product(*자리후보):
                    칠 = [sum(칸[c] for 칸 in 배치) for c in 색들]
                    if 조건["구멍 수 같음"] and len(set(칠)) != 1:
                        continue
                    out.append((甲순서, 乙순서, 배치))
    return out


def 모든해():
    return sorted({sum(1 for 칸 in 배치 if all(칸.values())) for _, _, 배치 in 경우들()})


def 답():
    h = 모든해()
    return h[0] if len(h) == 1 else h


def 오답값():
    甲순서, 乙순서, 배치 = 경우들()[0]
    가려짐 = sum(1 for i in range(9) if 甲본[i] == 甲순서[0] and 乙본[i] == 乙순서[0])   # 맨 위 둘이 모두 칠해진 자리
    칠 = sum(배치[i][甲순서[0]] for i in range(9))
    드러남 = sum(1 for i in range(9) if 甲본[i] == 甲순서[1] or 乙본[i] == 乙순서[1])
    return {"②": 가려짐, "③": 9 - 칠, "④": 칠, "⑤": 드러남 + 가려짐}


if __name__ == "__main__":
    E = 경우들()
    print(len(E), {(a, b) for a, b, _ in E}, 모든해(), 오답값())
    for c in 조건:
        조건[c] = False
        print(c, "끔 →", 모든해())
        조건[c] = True
