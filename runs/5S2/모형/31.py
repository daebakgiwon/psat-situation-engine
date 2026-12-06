# 31번 모형 — 주민 120명, 두 안(가ㆍ나) 찬반 설문 1차ㆍ2차
# 칸: 둘다 찬성(p), 가안만 찬성(q), 나안만 찬성(r), 둘다 반대(s). 2차는 뒤에 2를 붙임.
N = 120

def 모든해():
    해 = []
    for p in range(N + 1):
        for q in range(N + 1 - p):
            for r in range(N + 1 - p - q):
                s = N - p - q - r
                if s != 2 * q:                      # 조건 4: 1차 둘다 반대 = 가안만 찬성의 두 배
                    continue
                for p2 in range(N + 1):
                    if p2 != p:                     # 조건 1: 둘다 찬성 수는 1차와 2차가 같다
                        continue
                    for q2 in range(N + 1 - p2):
                        if p2 + q2 != p + q + 20:   # 조건 2: 가안 찬성 2차가 20명 많다
                            continue
                        for r2 in range(N + 1 - p2 - q2):
                            if p2 + r2 != p + r - 10:   # 조건 3: 나안 찬성 2차가 10명 적다
                                continue
                            s2 = N - p2 - q2 - r2
                            if s2 != q2:            # 조건 5: 2차 둘다 반대 = 가안만 찬성
                                continue
                            해.append(s2)
    return sorted(set(해))

def 답():
    v = 모든해()
    return v[0] if len(v) == 1 else None

def 오답값():
    return {"①": "2차 가안에만 찬성한 사람 수(50)에서 나안 감소분 10을 뺀 값",
            "③": "1차에서 두 안에 모두 반대한 사람 수(60)",
            "④": "1차 두 안 모두 반대(60)에 가안 증가분의 절반(10)을 더한 값",
            "⑤": "1차 가안에만 찬성한 사람 수(30)와 2차 가안에만 찬성한 사람 수(50)를 더한 값"}
