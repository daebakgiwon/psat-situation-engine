"""논평 검사 (v0.6, 2026-12-28) — engine/지시/논평.md 의 틀대로인지 본다.

python3 tools/comment_check.py 5S4 [번호 …]
[고침] 첫 문장 '참고 기출은 ○년 ○번입니다.'(닻과 같은지), '…능력을 평가합니다.'로 맺음, 출제 과정의 말,
       구어ㆍAI 말투, 길이(160~400자 밖), '정답 선지(②)'의 번호가 정답과 다름, 합니다체가 아닌 문장
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine.common import load_json, run_dir  # noqa: E402

PROCESS = re.compile(r"설계|닻|모형|블라인드|점검|고침|에이전트|엔진|초안|함정|출제자|피하려")
COLLOQ = re.compile(r"(?<!들어갈 )말을|읽어야|보아야|봐야|따져야|헷갈|넘어가|막히|끌리|센다|세어|잡는다|가린다|가른다|지운다|핵심이다|포인트|하면 됩니다|선택했다면")


def check(n, x):
    t = (x.get("논평") or "").strip()
    if not t:
        return [f"{n:02d} [논평: 없음]"]
    bad = []
    y, k = x["닻"].split("-")[0], int(x["닻"].split("-")[-1])
    if not t.startswith(f"참고 기출은 {y}년 {k}번입니다."):
        bad.append(f"{n:02d} [논평: 첫 문장] '참고 기출은 {y}년 {k}번입니다.'로 연다")
    if not re.search(r"능력을 평가합니다\.$", t):
        bad.append(f"{n:02d} [논평: 맺음] '…능력을 평가합니다.'로 맺는다")
    for m in PROCESS.finditer(t):
        bad.append(f"{n:02d} [논평: 출제 과정] '{m.group(0)}'")
    for m in COLLOQ.finditer(t):
        bad.append(f"{n:02d} [논평: 구어ㆍAI 말투] '{m.group(0)}'")
    if not 160 <= len(t) <= 400:
        bad.append(f"{n:02d} [논평: 길이 {len(t)}자] 200~320자(시간 운용 문장이 있으면 380자까지)")
    m = re.search(r"정답 선지\(([①②③④⑤])\)", t)
    if m and m.group(1) != x.get("정답"):
        bad.append(f"{n:02d} [논평: 정답 번호] {m.group(1)} ≠ {x.get('정답')}")
    for s in re.split(r"(?<=다\.)\s+", t):
        if s and not s.rstrip().endswith("니다."):
            bad.append(f"{n:02d} [논평: 합니다체가 아님] …{s[-20:]}")
    return bad


def main():
    run = run_dir(sys.argv[1])
    plan = load_json(run / "plan.json")
    want = {int(a) for a in sys.argv[2:]} or {s["번호"] for s in plan["자리"]}
    bad = []
    for s in plan["자리"]:
        n = s["번호"]
        p = run / "draft" / f"{n:02d}.json"
        if n in want and p.exists():
            bad += check(n, load_json(p))
    print("\n".join(bad))
    print(f"논평 검사: [고침] {len(bad)}")


if __name__ == "__main__":
    main()
