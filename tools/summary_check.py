"""총평 검사 (v1.34, 2026-12-09) — 회차 해설지 첫머리의 총평이 엔진/지시/총평.md 의 틀대로인지 본다.

사용자(2026-12-09): "구어적 표현 사용하지 말기", "시험지 전체의 관점에서 어떤 걸 중점으로 제작되었는지",
"시험을 구체적으로 어떤 프로세스로 만들었는지는 비밀로 해야지", "'이렇게 만들어서 수험생들에게 어떤 효과가 있다' 이런 방향으로",
"문어체는 지켜야지", "반드시 세 가지로 고정할 필요는 없어".

python3 tools/summary_check.py 총평.md
python3 tools/summary_check.py --text "…"

[고침]  출제 과정의 말(설계안ㆍ패킷ㆍ닻ㆍ풀이자 …), 구어(풀게 됩니다ㆍ만나게 됩니다 …), 첫 문장 꼴('…, N 가지에 중점을 두고 제작하였습니다'),
        중점(①②…)의 개수와 문단 머리(첫째ㆍ둘째 …)의 개수가 다름, 합니다체가 아닌 문장
[확인]  길이(850~1,100자 밖), 효과로 맺지 않은 문단(…할 수 있습니다ㆍ…에 기여합니다ㆍ…에 적합합니다), 시간 점검 문장이 없음
"""
import re
import sys

PROCESS = re.compile(r"모형|설계안|컨펌|패킷|닻|풀이자|블라인드|점검자|초안|고침|에이전트|엔진|학술 자료|사실관계를|소재가 겹치지|중복|압축하고|곁가지|덜어|분석하여|채우기 어려")
COLLOQ = re.compile(r"풀게 됩니다|만나게 됩니다|빨라지|흔들리지 않|(?<!들어갈 )말을|읽어야|보아야|봐야|따져야|헷갈|넘어가|막히|끌리|거든요|잖아|-요\b")
NUM = {1: "한", 2: "두", 3: "세", 4: "네", 5: "다섯"}
HEADS = ["첫째", "둘째", "셋째", "넷째", "다섯째"]
EFFECT = re.compile(r"(수 있습니다|기여합니다|적합합니다|도움이 됩니다|대응할 수 있습니다|점검해 보시기 바랍니다)\.?$")


def check(text):
    hard, soft = [], []
    paras = [p.strip().lstrip("> ").strip() for p in text.strip().split("\n") if p.strip() and not p.startswith("#")]
    if not paras:
        return ["[총평: 없음]"], []
    first = paras[0]
    marks = re.findall(r"[①②③④⑤]", first)
    m = re.search(r"(한|두|세|네|다섯) 가지에 중점을 두고 제작하였습니다\.?$", first)
    if not m:
        hard.append("[총평: 첫 문장] '<시험 이름> 상황판단은 ① … ② …, N 가지에 중점을 두고 제작하였습니다.'로 쓴다")
    elif NUM.get(len(marks)) != m.group(1):
        hard.append(f"[총평: 중점 개수] ①②…가 {len(marks)}개인데 '{m.group(1)} 가지'라고 했다")
    body = paras[1:]
    want = HEADS[:len(marks)]
    got = [p.split(",")[0] for p in body]
    if got != want:
        hard.append(f"[총평: 문단 머리] 중점 {len(marks)}개면 문단도 {', '.join(want)}로 연다 — 지금 {', '.join(got)}")
    for mm in PROCESS.finditer(text):
        hard.append(f"[총평: 출제 과정] '{mm.group(0)}' — 수험생이 읽는 글이다. 만드는 과정은 쓰지 않는다")
    for mm in COLLOQ.finditer(text):
        hard.append(f"[총평: 구어] '{mm.group(0)}' — 문어로 쓴다(배치되어 있습니다ㆍ확정됩니다ㆍ…하는 데 기여합니다)")
    for p in paras:
        for s in re.split(r"(?<=[.])\s+", p):
            s0 = s.rstrip(". ")
            if s0 and not re.search(r"(니다|습니다|바랍니다)$", s0):
                hard.append(f"[총평: 합니다체가 아님] …{s0[-20:]}")
    n = len("".join(paras))
    lo = 780 if len(got) == 2 else 850   # v1.36.2: 중점이 둘이면 짧아도 된다(기원 2026-12-28 S13)
    if not lo <= n <= 1100:
        soft.append(f"[총평: 길이 {n}자] 900~1,000자 안팎(중점이 둘이면 800~900자도 됨, v1.36.2)")
    for i, p in enumerate(body):
        if not EFFECT.search(p.rstrip()):
            soft.append(f"[총평: {got[i] if i < len(got) else i + 1} 문단] 수험생에게 주는 효과로 맺는지 본다: …{p[-30:]}")
    if "시간" not in (body[-1] if body else ""):
        soft.append("[총평: 시간 점검] 마지막 문단 끝에 난도가 높은 문항과 시간 점검을 둔다")
    return hard, soft


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
        return
    text = a[1] if a[0] == "--text" else open(a[0], encoding="utf-8").read()
    hard, soft = check(text)
    for x in hard:
        print("[고침]", x)
    for x in soft:
        print("[확인]", x)
    print(f"총평 검사: [고침] {len(hard)}, [확인] {len(soft)}")
    sys.exit(1 if hard else 0)


if __name__ == "__main__":
    main()
