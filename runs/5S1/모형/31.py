# 31번 모형 — 원탁에서 한 사람씩 걸러 빠지기(남기기ㆍ빼기 번갈아), 인원 30 ～ 40명
def 남는사람(n):
    사람 = list(range(1, n + 1))
    i = 0          # 지금 차례인 사람의 자리
    남기기 = True  # 1번은 남긴다
    while len(사람) > 1:
        if 남기기:
            i = (i + 1) % len(사람)
        else:
            사람.pop(i)
            i = i % len(사람)
        남기기 = not 남기기
    return 사람[0]

def 모든해():
    return [남는사람(n) for n in range(30, 41)]

def 답():
    선지 = [19, 21, 23, 27, 31]
    가능 = [v for v in 선지 if v in 모든해()]
    assert len(가능) == 1
    return 가능[0]
